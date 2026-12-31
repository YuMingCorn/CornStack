# Generate the Claude Code and Codex versions of the agents and skills into .\targets\.
# Source of truth: .\agents\*.md (Antigravity format), .\skills\<name>\ (Agent Skills format),
# and .\plugin.json (plugin metadata).
# Never edit files under .\targets\ by hand; rerun this script instead.
# Usage: powershell -ExecutionPolicy Bypass -File .\build.ps1 [-OutDir <path>]
# (Kept ASCII-only so Windows PowerShell 5.1 parses it under any code page.)

param(
    [string]$OutDir = '',
    [switch]$Quiet
)

$ErrorActionPreference = 'Stop'
$repo = $PSScriptRoot
$out  = if ($OutDir) { [IO.Path]::GetFullPath($OutDir) } else { Join-Path $repo 'targets' }
$outParent = Split-Path $out -Parent
if (-not (Test-Path $outParent)) { New-Item -ItemType Directory -Force $outParent | Out-Null }
$stage = Join-Path $outParent (".corn_stack_stage_" + [Guid]::NewGuid().ToString('N'))

# Claude Code per-agent tool boundaries. Model is intentionally omitted so agents inherit the session model.
$claudeAgentConfig = @{
    'corn-audit'        = @{ tools = 'Read, Grep, Glob, Bash'; disallowedTools = 'Write, Edit, NotebookEdit' }
    'corn-builder'      = @{}
    'corn-checker'      = @{ tools = 'Read, Grep, Glob, Bash'; disallowedTools = 'Write, Edit, NotebookEdit' }
    'corn-explore'      = @{ tools = 'Read, Grep, Glob, Bash'; disallowedTools = 'Write, Edit, NotebookEdit' }
    'corn-search'       = @{ tools = 'Read, Grep, Glob, Bash'; disallowedTools = 'Write, Edit, NotebookEdit' }
    'corn-web-research' = @{ tools = 'WebSearch, WebFetch' }
    'corn-worker'       = @{}
}

# Claude Code per-skill argument hints shown in the slash-command menu (all optional, natural language first).
$claudeSkillHints = @{
    'arch-audit'       = "[optional path or question]"
    'corn-help'        = "[optional question about setup, /corn-mode, skills, or troubleshooting]"
    'corn-mode'        = "[describe what you want in plain language]"
    'create-diagram'   = "[optional path, --type, or topic]"
    'doc-write'        = "[optional file, flag (--mode/--unslop-only/--drift-audit), or goal]"
    'drill-with-docs'  = "[optional question, path, --doc <path>, or --no-write]"
    'forge'            = "[optional optimization goal or path]"
    'lexicon'          = "[optional fuzzy request, draft prompt, topic, or path]"
    'linus-review'     = "[optional PR, commit range, path, --design-only, or --strict-diff]"
    'reflect'          = "[optional focus area, diff range, or lesson notes]"
    'setup-corn-stack' = "[leave blank for interactive model setup]"
    'structural-guard' = "[optional path, commit range, or rule goal]"
    'verify'           = "[optional --test-audit, --adversarial, --dogfood, or target path]"
}

# Fallback tool mapping from Antigravity tool names to Claude Code tool names.
$agyToClaudeTools = @{
    'read_file'   = @('Read')
    'edit_file'   = @('Edit')
    'write_file'  = @('Write')
    'run_command' = @('Bash')
    'manage_task' = @()
    'search_web'  = @('WebSearch', 'WebFetch')
}

$utf8 = New-Object Text.UTF8Encoding($false)

function Join-Paths([string[]]$parts) {
    $acc = $parts[0]
    for ($i = 1; $i -lt $parts.Length; $i++) { $acc = Join-Path $acc $parts[$i] }
    return $acc
}

function Read-Text([string]$path) {
    return [IO.File]::ReadAllText($path, $utf8).Replace("`r`n", "`n")
}

function Write-Text([string]$path, [string]$text) {
    $dir = Split-Path $path -Parent
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
    $text = $text.Replace("`r`n", "`n").TrimEnd("`n") + "`n"
    [IO.File]::WriteAllText($path, $text, $utf8)
}

function Unquote-Yaml([string]$v) {
    $v = $v.Trim()
    if ($v.Length -ge 2 -and $v[0] -eq '"' -and $v[-1] -eq '"') {
        $v = $v.Substring(1, $v.Length - 2)
        return $v.Replace('\"', '"').Replace('\\', '\')
    }
    if ($v.Length -ge 2 -and $v[0] -eq "'" -and $v[-1] -eq "'") {
        $v = $v.Substring(1, $v.Length - 2)
        return $v.Replace("''", "'")
    }
    return $v
}

# Parse Markdown YAML frontmatter with simple key: value and key: [list items].
function Read-Doc([string]$path) {
    $t = Read-Text $path
    if (-not $t.StartsWith("---`n")) { throw "$path does not start with frontmatter" }
    $end = $t.IndexOf("`n---`n", 4)
    if ($end -lt 0) { throw "$path has no closing frontmatter line" }
    $fm = [ordered]@{}
    $listKey = $null
    foreach ($line in $t.Substring(4, $end - 4).Split("`n")) {
        if ($line -match '^\s*-\s+(.*)$' -and $listKey) {
            $fm[$listKey] += @(Unquote-Yaml $Matches[1])
        } elseif ($line -match '^([A-Za-z][\w-]*):\s*(.*)$') {
            $k = $Matches[1]
            $v = $Matches[2].Trim()
            if ($v -eq '') {
                $fm[$k] = @()
                $listKey = $k
            } else {
                $fm[$k] = Unquote-Yaml $v
                $listKey = $null
            }
        } elseif ($line.Trim()) {
            throw "$path has frontmatter this script cannot parse: $line"
        }
    }
    return @{ fm = $fm; body = $t.Substring($end + 5).Trim("`n") }
}

# A double-quoted string that is valid in both YAML and TOML.
function Format-Quoted([string]$s) {
    return '"' + $s.Replace('\', '\\').Replace('"', '\"') + '"'
}

# Binary extensions copied as raw bytes instead of UTF-8 text.
$binaryExts = @('.png', '.jpg', '.jpeg', '.gif', '.webp', '.ico', '.bmp', '.tiff', '.woff', '.woff2', '.ttf', '.otf', '.pdf', '.zip', '.tar', '.gz')

if (Test-Path $stage) { Remove-Item -Recurse -Force $stage }
New-Item -ItemType Directory -Force $stage | Out-Null

try {

# ---- Claude Code Plugin Manifest (generated from root plugin.json) ----
$pluginJsonPath = Join-Path $repo 'plugin.json'
if (Test-Path $pluginJsonPath) {
    Write-Text (Join-Paths @($stage, 'claude', '.claude-plugin', 'plugin.json')) (Read-Text $pluginJsonPath)
}

# ---- Shared Agents (Antigravity source -> Claude Code & Codex) ----
$agentFiles = Get-ChildItem (Join-Path $repo 'agents') -Filter '*.md' | Sort-Object Name
foreach ($f in $agentFiles) {
    $doc  = Read-Doc $f.FullName
    $name = $doc.fm['name']; $desc = $doc.fm['description']
    if (-not $name -or -not $desc) { throw "$($f.Name) needs name and description" }
    if ($doc.body.Contains("'''")) { throw "$($f.Name) body contains ''' and cannot go into a TOML literal string" }

    # Claude Code: Markdown + YAML. No model field = inherit session model.
    $cl = @('---', "name: $name", "description: $(Format-Quoted $desc)")
    if ($claudeAgentConfig.ContainsKey($name)) {
        $cfg = $claudeAgentConfig[$name]
        if ($cfg['tools']) { $cl += "tools: $($cfg['tools'])" }
        if ($cfg['disallowedTools']) { $cl += "disallowedTools: $($cfg['disallowedTools'])" }
    } elseif ($doc.fm['tools']) {
        $mapped = @()
        foreach ($tool in $doc.fm['tools']) {
            if ($agyToClaudeTools.ContainsKey($tool)) { $mapped += $agyToClaudeTools[$tool] }
        }
        $mapped = @($mapped | Select-Object -Unique)
        if ($mapped.Count -gt 0) { $cl += "tools: $($mapped -join ', ')" }
    }
    $cl += '---'
    Write-Text (Join-Paths @($stage, 'claude', 'agents', "$name.md")) (($cl -join "`n") + "`n" + $doc.body)

    # Codex: TOML. No model = inherit. Tool limits are enforced by instructions.
    $cx = @(
        "# Generated by build.ps1 from agents/$($f.Name). Do not edit by hand.",
        "name = $(Format-Quoted $name)",
        "description = $(Format-Quoted $desc)",
        "developer_instructions = '''",
        $doc.body,
        "'''"
    )
    Write-Text (Join-Paths @($stage, 'codex', 'agents', "$name.toml")) ($cx -join "`n")
    if (-not $Quiet) { Write-Host "Built agent $name" }
}

# ---- Shared Skills (Agent Skills source -> Claude Code & Codex) ----
$skillDirs = Get-ChildItem (Join-Path $repo 'skills') -Directory | Where-Object { $_.Name -ne 'synced' } | Sort-Object Name
foreach ($d in $skillDirs) {
    $s = $d.Name
    $srcDir = $d.FullName
    $doc = Read-Doc (Join-Path $srcDir 'SKILL.md')
    if ($doc.fm['name'] -ne $s) { throw "skills/$s/SKILL.md: name must equal the folder name" }
    if ($doc.fm['description'].Length -gt 1024) { throw "skills/$s/SKILL.md: description is over 1024 characters" }

    # Claude Code skill copy (adds disable-model-invocation and optional argument-hint).
    $clDst = Join-Paths @($stage, 'claude', 'skills', $s)
    $clFm = @('---', "name: $s", "description: $(Format-Quoted $doc.fm['description'])")
    if ($claudeSkillHints.ContainsKey($s)) {
        $clFm += "argument-hint: $(Format-Quoted $claudeSkillHints[$s])"
    }
    $clFm += 'disable-model-invocation: true'
    $clFm += '---'
    Write-Text (Join-Path $clDst 'SKILL.md') (($clFm -join "`n") + "`n`n" + $doc.body)

    # Codex skill copy (Agent Skills frontmatter + agents/openai.yaml).
    $cxDst = Join-Paths @($stage, 'codex', 'skills', $s)
    $cxFm = @('---', "name: $s", "description: $(Format-Quoted $doc.fm['description'])", '---')
    Write-Text (Join-Path $cxDst 'SKILL.md') (($cxFm -join "`n") + "`n`n" + $doc.body)
    Write-Text (Join-Paths @($cxDst, 'agents', 'openai.yaml')) "policy:`n  allow_implicit_invocation: false"

    # Copy any companion files (scripts, references, playbooks, etc.) into both targets.
    Get-ChildItem $srcDir -Recurse -File | Where-Object { $_.Name -ne 'SKILL.md' -and $_.FullName -notmatch '[\\/]__pycache__[\\/]' } | ForEach-Object {
        $rel = $_.FullName.Substring($srcDir.Length + 1)
        $clTarget = Join-Path $clDst $rel
        $cxTarget = Join-Path $cxDst $rel
        if ($binaryExts -contains $_.Extension.ToLowerInvariant()) {
            foreach ($dest in @($clTarget, $cxTarget)) {
                $destDir = Split-Path $dest -Parent
                if (-not (Test-Path $destDir)) { New-Item -ItemType Directory -Force $destDir | Out-Null }
                [IO.File]::Copy($_.FullName, $dest, $true)
            }
        } else {
            $content = Read-Text $_.FullName
            Write-Text $clTarget $content
            Write-Text $cxTarget $content
        }
    }
    if (-not $Quiet) { Write-Host "Built skill $s" }
}

# Swap staging directory into target output only after all builds succeed (same volume).
if (Test-Path $out) { Remove-Item -Recurse -Force $out }
Move-Item -Path $stage -Destination $out

} finally {
    if (Test-Path $stage) { Remove-Item -Recurse -Force $stage -ErrorAction SilentlyContinue }
}
