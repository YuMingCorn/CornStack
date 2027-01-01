# Check that the repo is consistent before a commit (Zero-Python Architecture Fitness Function).
# Checks:
#   1. Shared Antigravity agents (agents/*.md): name, description, subagent/mainAgent, valid tools,
#      ADR 0002 no-model/no-versioned-slug guard, read-only shell mutation guard.
#   2. Shared skills (skills/*/SKILL.md): name, concise harness-neutral description <= 300 chars
#      (no 'Use only when', no /<name> or $<name> prefix), disable-model-invocation: true,
#      ADR 0002 no-model/no-versioned-slug guard, leaf principle count budget <= 12.
#   3. README.md and README.zh-TW.md list every agent (`name`) and skill (`/name`), H2/H3 symmetry,
#      and zh-TW terminology / em-dash hygiene on README.zh-TW.md.
#   4. build.ps1 -OutDir <temp> produces no diff in targets/ (honors -SkipTargetsDiff).
#   5. All .ps1 files (excluding .git, targets, local-backups) are ASCII-only, and tracked source
#      text files use LF line endings.
#   6. Manifests (plugin.json, .claude-plugin/marketplace.json, targets/), versions, README badges,
#      build.ps1 map parity ($claudeAgentConfig / $claudeSkillHints), Claude argument-hint,
#      Codex allow_implicit_invocation: false.
#   7. Relative Markdown links and skill path pointers exist (ignoring fenced code blocks) across
#      sources AND targets/{claude,codex} (blocking escaping links); tool-neutral skill prose.
#   8. Layered skill architecture boundaries & Zero-Python fitness check (zero .py under skills/,
#      directory hygiene, one-way deps, corn-mode/corn-help/recipes.md coverage, Principles Index
#      title parity, legacy unprefixed subagent name guard).
#   9. VCS ignore hygiene on agents/, skills/, and evals/.
#  10. Optional (-CheckLocalPlugin): local Antigravity plugin sync check & agy plugin validate.
# Usage:
#   powershell -ExecutionPolicy Bypass -File .\check.ps1 [-RepoRoot <path>] [-SkipTargetsDiff] [-CheckLocalPlugin]
#   powershell -ExecutionPolicy Bypass -File .\check.ps1 -SelfTest
# (Kept ASCII-only so Windows PowerShell 5.1 and cross-platform pwsh parse it under any code page.)

param(
    [string]$RepoRoot = '',
    [switch]$SkipTargetsDiff,
    [switch]$CheckLocalPlugin,
    [switch]$SelfTest
)

$ErrorActionPreference = 'Stop'
$utf8 = New-Object Text.UTF8Encoding($false)
$validAgyTools = @('read_file', 'edit_file', 'write_file', 'run_command', 'manage_task', 'search_web')
$readOnlyAgents = @('corn-audit', 'corn-checker', 'corn-explore', 'corn-search')
$versionedSlugRegex = '\b(?:claude-(?:opus|sonnet|haiku|fable)-\d|gemini-\d+(?:\.\d+)?-[a-z0-9-]+|gpt-\d+(?:\.\d+)?[a-z0-9-]*|o[134]-(?:mini|pro|preview))\b'
$harnessPrefixRegex = '(?<![A-Za-z0-9_.-])(?:/(?:corn-stack:)?|\$)[a-z][a-z0-9-]*(?![A-Za-z0-9_.:/-])'
$zhTwBannedRules = @(
    @{ label = 'em-dash (U+2014)'; pattern = '\u2014' },
    @{ label = 'zhenxiang-laiyuan'; pattern = '\u771f\u76f8\u4f86\u6e90' },
    @{ label = 'jieou'; pattern = '\u89e3\u8026' },
    @{ label = 'huihua'; pattern = '\u6703\u8a71' },
    @{ label = 'moren'; pattern = '\u9ed8\u8a8d' },
    @{ label = 'bendi'; pattern = '\u672c\u5730' },
    @{ label = 'huancun'; pattern = '\u7de9\u5b58' },
    @{ label = 'shuju'; pattern = '\u6578\u64da' },
    @{ label = 'youhua'; pattern = '\u512a\u5316' },
    @{ label = 'neicun'; pattern = '\u5167\u5b58' },
    @{ label = 'bingfa'; pattern = '\u4e26\u767c' },
    @{ label = 'rizhi'; pattern = '\u65e5\u8a8c' },
    @{ label = 'baocuo'; pattern = '\u5831\u932f' },
    @{ label = 'paicha'; pattern = '\u6392\u67e5' },
    @{ label = 'buding'; pattern = '\u88dc\u4e01' }
)

function Join-Paths([string[]]$parts) {
    $acc = $parts[0]
    for ($i = 1; $i -lt $parts.Length; $i++) { $acc = Join-Path $acc $parts[$i] }
    return $acc
}

function Get-RelPath([string]$full, [string]$base) {
    $b = $base.TrimEnd('\', '/')
    return $full.Substring($b.Length + 1).Replace('\', '/')
}

function Read-Text([string]$path) { return [IO.File]::ReadAllText($path, $utf8).Replace("`r`n", "`n") }

function Write-Utf8Lf([string]$path, [string]$text) {
    $dir = Split-Path $path -Parent
    if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
    $norm = $text.Replace("`r`n", "`n").TrimEnd("`n") + "`n"
    [IO.File]::WriteAllText($path, $norm, $utf8)
}

function Unquote-Yaml([string]$v) {
    $v = $v.Trim()
    if ($v.Length -ge 2 -and $v[0] -eq '"' -and $v[-1] -eq '"') { return $v.Substring(1, $v.Length - 2).Replace('\"', '"').Replace('\\', '\') }
    if ($v.Length -ge 2 -and $v[0] -eq "'" -and $v[-1] -eq "'") { return $v.Substring(1, $v.Length - 2).Replace("''", "'") }
    return $v
}

function Read-Frontmatter([string]$path) {
    $t = Read-Text $path; $fm = @{}
    if (-not $t.StartsWith("---`n")) { return $fm }
    $end = $t.IndexOf("`n---`n", 4)
    if ($end -lt 0) { throw "$path has unclosed frontmatter" }
    $listKey = $null
    $seenKeys = @{}
    foreach ($line in $t.Substring(4, $end - 4).Split("`n")) {
        if ($line -match '^\s*-\s+(.*)$' -and $listKey) {
            $fm[$listKey] += @(Unquote-Yaml $Matches[1])
        } elseif ($line -match '^([A-Za-z][\w-]*):\s*(.*)$') {
            $k = $Matches[1]; $v = $Matches[2].Trim()
            if ($seenKeys.ContainsKey($k)) { throw "duplicate frontmatter key '$k'" }
            $seenKeys[$k] = $true
            if ($v -eq '') {
                $fm[$k] = @(); $listKey = $k
            } else {
                $isQuoted = ($v.Length -ge 2 -and (($v[0] -eq '"' -and $v[-1] -eq '"') -or ($v[0] -eq "'" -and $v[-1] -eq "'")))
                if (-not $isQuoted) {
                    if ($v -match ':\s') { throw "unquoted frontmatter value for '$k' contains ': '" }
                    if ($v -match '^[*&!|>%@`\[\{]') { throw "unquoted frontmatter value for '$k' starts with a YAML indicator character" }
                }
                $fm[$k] = Unquote-Yaml $v; $listKey = $null
            }
        } elseif ($line.Trim()) {
            throw "unparseable frontmatter line: $line"
        }
    }
    return $fm
}

function Get-FrontmatterAndBody([string]$text) {
    if ($text.StartsWith("---`n")) {
        $end = $text.IndexOf("`n---`n", 4)
        if ($end -ge 0) {
            return @{ fm = $text.Substring(4, $end - 4); body = $text.Substring($end + 5) }
        }
    }
    return @{ fm = ''; body = $text }
}

function Strip-FencedCodeBlocks([string]$text) {
    $out = New-Object System.Collections.Generic.List[string]
    $inFence = $false; $fenceChar = ''; $fenceLen = 0
    foreach ($line in $text.Split("`n")) {
        $trimmed = $line.TrimStart()
        if (-not $inFence) {
            if ($trimmed -match '^(`{3,}|~{3,})') { $inFence = $true; $fenceChar = $Matches[1][0]; $fenceLen = $Matches[1].Length; continue }
            $out.Add($line)
        } elseif ($trimmed -match ("^" + [regex]::Escape([string]$fenceChar) + "{$fenceLen,}\s*$")) { $inFence = $false }
    }
    return ($out -join "`n")
}

function Get-TreeSnapshot([string]$dir) {
    $map = @{}
    if (-not (Test-Path $dir)) { return $map }
    $full = (Resolve-Path $dir).Path.TrimEnd('\', '/')
    foreach ($f in (Get-ChildItem $full -Recurse -File | Sort-Object FullName)) {
        $map[(Get-RelPath $f.FullName $full)] = (Get-FileHash $f.FullName).Hash
    }
    return $map
}

function Get-PsMapKeys([string]$text, [string]$varName) {
    $m = [regex]::Match($text, "(?ms)\$" + [regex]::Escape($varName) + "\s*=\s*@\{(.*?)^\}")
    if (-not $m.Success) { return $null }
    $keys = @()
    foreach ($km in [regex]::Matches($m.Groups[1].Value, "(?m)^\s*'([a-z0-9-]+)'\s*=")) {
        $keys += $km.Groups[1].Value
    }
    return @($keys | Sort-Object -Unique)
}

function Get-PluginBundleSnapshot([string]$root) {
    $map = @{}
    if (-not (Test-Path $root)) { return $map }
    $full = (Resolve-Path $root).Path.TrimEnd('\', '/')
    $pjPath = Join-Path $full 'plugin.json'
    if (Test-Path $pjPath) { $map['plugin.json'] = (Get-FileHash $pjPath).Hash }
    foreach ($sub in @('agents', 'skills')) {
        $subDir = Join-Path $full $sub
        if (-not (Test-Path $subDir)) { continue }
        foreach ($f in (Get-ChildItem $subDir -Recurse -File | Where-Object { $_.FullName -notmatch '[\\/]synced[\\/]' } | Sort-Object FullName)) {
            $map[(Get-RelPath $f.FullName $full)] = (Get-FileHash $f.FullName).Hash
        }
    }
    return $map
}

function Invoke-RepoCheck([string]$repo, [switch]$SkipTargetsDiff, [switch]$CheckLocalPlugin, [string]$LocalPluginRoot = '') {
    $problems = New-Object System.Collections.Generic.List[string]

    function Read-JsonChecked([string]$path, [string]$label) {
        if (-not (Test-Path $path)) { $problems.Add("${label}: missing"); return $null }
        try { return (Read-Text $path) | ConvertFrom-Json }
        catch { $problems.Add("${label}: invalid JSON ($($_.Exception.Message))"); return $null }
    }

    # 1. Shared Antigravity Agents
    $agents = @()
    $agentsDir = Join-Path $repo 'agents'
    if (Test-Path $agentsDir) {
        foreach ($f in (Get-ChildItem $agentsDir -Filter '*.md' | Sort-Object Name)) {
            try { $fm = Read-Frontmatter $f.FullName } catch { $problems.Add("agents/$($f.Name): $($_.Exception.Message)"); continue }
            if (-not $fm['name'] -or -not $fm['description']) { $problems.Add("agents/$($f.Name): needs name and description"); continue }
            if ($fm['name'] -cne $f.BaseName) { $problems.Add("agents/$($f.Name): name '$($fm['name'])' differs from the file name") }
            if ($fm['name'] -cnotmatch '^[a-z0-9_-]+$') { $problems.Add("agents/$($f.Name): name must be lowercase letters, digits, - or _") }
            if ($fm.ContainsKey('model')) { $problems.Add("agents/$($f.Name): ADR 0002 violation - must not pin 'model:' (inherit by default)") }
            if ($fm['subagent'] -ne 'true') { $problems.Add("agents/$($f.Name): subagent must be true") }
            if ($fm['mainAgent'] -ne 'false') { $problems.Add("agents/$($f.Name): mainAgent must be false") }
            if (-not $fm['tools'] -or $fm['tools'].Count -eq 0) { $problems.Add("agents/$($f.Name): tools list is missing or empty") }
            else { foreach ($tool in $fm['tools']) { if ($validAgyTools -notcontains $tool) { $problems.Add("agents/$($f.Name): unknown Antigravity tool '$tool'") } } }
            $parts = Get-FrontmatterAndBody (Read-Text $f.FullName)
            $cleanBody = Strip-FencedCodeBlocks $parts.body
            if ($cleanBody -match $versionedSlugRegex) { $problems.Add("agents/$($f.Name): ADR 0002 violation - versioned model slug '$($Matches[0])'") }
            if (($readOnlyAgents -contains $fm['name']) -and (-not $cleanBody.Contains('Do not use shell commands to modify project files'))) {
                $problems.Add("agents/$($f.Name): read-only agent missing shell mutation ban ('Do not use shell commands to modify project files')")
            }
            $agents += $fm['name']
        }
    }

    # 2. Shared Skills
    $skills = @()
    $skillsDir = Join-Path $repo 'skills'
    if (Test-Path $skillsDir) {
        foreach ($d in (Get-ChildItem $skillsDir -Directory | Where-Object { $_.Name -ne 'synced' } | Sort-Object Name)) {
            $file = Join-Path $d.FullName 'SKILL.md'
            if (-not (Test-Path $file)) { $problems.Add("skills/$($d.Name): no SKILL.md"); continue }
            try { $fm = Read-Frontmatter $file } catch { $problems.Add("skills/$($d.Name)/SKILL.md: $($_.Exception.Message)"); continue }
            if ($fm['name'] -cne $d.Name) { $problems.Add("skills/$($d.Name)/SKILL.md: name '$($fm['name'])' differs from the folder name") }
            if ($fm.ContainsKey('model')) { $problems.Add("skills/$($d.Name)/SKILL.md: ADR 0002 violation - must not pin 'model:'") }
            if (-not $fm['description']) { $problems.Add("skills/$($d.Name)/SKILL.md: no description") }
            else {
                $desc = [string]$fm['description']
                if ($desc.Length -gt 300) { $problems.Add("skills/$($d.Name)/SKILL.md: description exceeds 300 chars ($($desc.Length))") }
                if ($desc -match 'Use only when') { $problems.Add("skills/$($d.Name)/SKILL.md: remove redundant 'Use only when ...' suffix (explicit invocation is enforced by frontmatter and openai.yaml)") }
                if ($desc -match $harnessPrefixRegex) { $problems.Add("skills/$($d.Name)/SKILL.md: description must not hardcode harness invocation prefix '$($Matches[0])'") }
            }
            if ($fm['disable-model-invocation'] -ne 'true') { $problems.Add("skills/$($d.Name)/SKILL.md: disable-model-invocation must be true") }
            $byteLen = (Get-Item $file).Length
            $maxBytes = if ($d.Name -eq 'corn-mode') { 8500 } elseif ($d.Name.StartsWith('principle-')) { 1800 } else { 8000 }
            if ($byteLen -gt $maxBytes) {
                $problems.Add("skills/$($d.Name)/SKILL.md: size $byteLen B exceeds Information Hierarchy ratchet ($maxBytes B) - move branch details into references/")
            }
            $skills += $d.Name
        }
    }
    $principleSkills = @($skills | Where-Object { $_.StartsWith('principle-') })
    if ($principleSkills.Count -gt 12) {
        $problems.Add("skills/: leaf principle count ($($principleSkills.Count)) exceeds budget of 12 (replace rather than expand)")
    }
    $playbooksDir = Join-Paths @($repo, 'skills', 'corn-mode', 'playbooks')
    $playbookFiles = if (Test-Path $playbooksDir) { @(Get-ChildItem $playbooksDir -File -Filter '*.md' | Sort-Object Name) } else { @() }

    # 3. READMEs (every agent, skill, and playbook listed + bilingual H2/H3 structural symmetry)
    $readmeStats = @{}
    foreach ($rm in @('README.md', 'README.zh-TW.md')) {
        $path = Join-Path $repo $rm
        if (-not (Test-Path $path)) { $problems.Add("${rm}: missing"); continue }
        $t = Read-Text $path
        foreach ($a in $agents) { if (-not $t.Contains("``$a``")) { $problems.Add("${rm}: agent $a is not listed") } }
        foreach ($s in $skills) { if (-not $t.Contains("``/$s``")) { $problems.Add("${rm}: skill /$s is not listed") } }
        foreach ($pb in $playbookFiles) {
            if (-not $t.Contains("playbooks/$($pb.Name)")) { $problems.Add("${rm}: playbook 'playbooks/$($pb.Name)' is not listed") }
        }
        $cleanRm = Strip-FencedCodeBlocks $t
        $h2Count = [regex]::Matches($cleanRm, '(?m)^##\s+').Count
        $h3Count = [regex]::Matches($cleanRm, '(?m)^###\s+').Count
        $readmeStats[$rm] = @{ h2 = $h2Count; h3 = $h3Count }
    }
    if ($readmeStats.ContainsKey('README.md') -and $readmeStats.ContainsKey('README.zh-TW.md')) {
        if ($readmeStats['README.md'].h2 -ne $readmeStats['README.zh-TW.md'].h2) {
            $problems.Add("README symmetry: README.md has $($readmeStats['README.md'].h2) H2 headings vs README.zh-TW.md $($readmeStats['README.zh-TW.md'].h2)")
        }
        if ($readmeStats['README.md'].h3 -ne $readmeStats['README.zh-TW.md'].h3) {
            $problems.Add("README symmetry: README.md has $($readmeStats['README.md'].h3) H3 headings vs README.zh-TW.md $($readmeStats['README.zh-TW.md'].h3)")
        }
    }
    $zhReadmePath = Join-Path $repo 'README.zh-TW.md'
    if (Test-Path $zhReadmePath) {
        $zhProse = [regex]::Replace((Strip-FencedCodeBlocks (Read-Text $zhReadmePath)), '`[^`]+`', '')
        foreach ($rule in $zhTwBannedRules) {
            if ([regex]::IsMatch($zhProse, $rule.pattern)) {
                $problems.Add("README.zh-TW.md: forbidden zh-TW term/punctuation '$($rule.label)'")
            }
        }
    }

    # 4. targets/ is up to date with build.ps1 (non-mutating: builds into a temp dir and diffs)
    if (-not $SkipTargetsDiff) {
        $tempOut = Join-Path ([IO.Path]::GetTempPath()) ("corn_stack_check_" + [Guid]::NewGuid().ToString('N'))
        try {
            $before = Get-TreeSnapshot (Join-Path $repo 'targets')
            $buildScript = Join-Path $repo 'build.ps1'
            if (-not (Test-Path $buildScript)) { $problems.Add('build.ps1: missing') }
            else {
                try {
                    & $buildScript -OutDir $tempOut -Quiet | Out-Null
                    $after = Get-TreeSnapshot $tempOut
                    $diffFiles = @($after.Keys | Where-Object { -not $before.ContainsKey($_) -or $before[$_] -ne $after[$_] }) + @($before.Keys | Where-Object { -not $after.ContainsKey($_) })
                    if ($diffFiles.Count -gt 0) {
                        $sample = ($diffFiles | Sort-Object | Select-Object -First 5) -join ', '
                        $problems.Add("targets/ is out of date ($($diffFiles.Count) files differ, e.g. $sample). Run build.ps1 and re-run check.ps1.")
                    }
                } catch {
                    $problems.Add("build.ps1 failed ($($_.Exception.Message))")
                }
            }
        } finally { if (Test-Path $tempOut) { Remove-Item -Recurse -Force $tempOut -ErrorAction SilentlyContinue } }
    }

    # 5. ASCII-only PowerShell scripts and LF line endings on tracked source text files
    foreach ($f in (Get-ChildItem $repo -Recurse -File -Filter '*.ps1' | Where-Object { $_.FullName -notmatch '[\\/](?:\.git|targets|local-backups)[\\/]' })) {
        $bad = @([IO.File]::ReadAllBytes($f.FullName) | Where-Object { $_ -gt 127 }).Count
        if ($bad -gt 0) { $problems.Add("$(Get-RelPath $f.FullName $repo): $bad non-ASCII bytes") }
    }
    $lfFiles = New-Object System.Collections.Generic.List[IO.FileInfo]
    foreach ($sub in @('agents', 'skills', 'docs', 'evals', '.github', '.claude-plugin')) {
        $subPath = Join-Path $repo $sub
        if (Test-Path $subPath) {
            foreach ($f in (Get-ChildItem $subPath -Recurse -File | Where-Object { $_.Extension -in '.md', '.json', '.yaml', '.yml' -and $_.FullName -notmatch '[\\/](?:synced|targets|local-backups|\.git)[\\/]' })) {
                $lfFiles.Add($f)
            }
        }
    }
    foreach ($f in (Get-ChildItem $repo -File | Where-Object { $_.Extension -in '.ps1', '.json' -or $_.Name -in 'README.md', 'README.zh-TW.md', 'GLOSSARY.md', 'SCOPE.md' })) {
        $lfFiles.Add($f)
    }
    foreach ($f in ($lfFiles | Sort-Object FullName -Unique)) {
        if ([IO.File]::ReadAllBytes($f.FullName) -contains 13) {
            $problems.Add("$(Get-RelPath $f.FullName $repo): contains CRLF (expected LF per .gitattributes)")
        }
    }

    # 6. Manifests, versions, README badges, build.ps1 map parity, Claude hints, Codex openai.yaml
    $pluginVersion = $null
    $pj = Read-JsonChecked (Join-Path $repo 'plugin.json') 'plugin.json'
    if ($pj) {
        if (-not $pj.name -or ($pj.name -cnotmatch '^[a-z0-9_-]+$')) { $problems.Add('plugin.json: name must be lowercase letters, digits, - or _') }
        if (-not $pj.version -or ($pj.version -cnotmatch '^\d+\.\d+\.\d+$')) { $problems.Add('plugin.json: version must be semver (MAJOR.MINOR.PATCH)') }
        else { $pluginVersion = $pj.version }
        if ($pj.description -and ([string]$pj.description).Length -gt 400) { $problems.Add("plugin.json: description exceeds 400 chars ($([string]$pj.description).Length)") }
    }

    $mj = Read-JsonChecked (Join-Paths @($repo, '.claude-plugin', 'marketplace.json')) '.claude-plugin/marketplace.json'
    if ($mj) {
        if (-not $mj.name -or -not $mj.plugins -or $mj.plugins.Count -eq 0) { $problems.Add('.claude-plugin/marketplace.json: needs name and at least one plugin entry') }
        else {
            foreach ($pe in $mj.plugins) {
                if ($pluginVersion -and ($pe.version -cne $pluginVersion)) { $problems.Add(".claude-plugin/marketplace.json: plugin '$($pe.name)' version '$($pe.version)' differs from plugin.json '$pluginVersion'") }
                if ($pe.description -and ([string]$pe.description).Length -gt 400) { $problems.Add(".claude-plugin/marketplace.json: plugin '$($pe.name)' description exceeds 400 chars ($([string]$pe.description).Length)") }
                if ((-not $SkipTargetsDiff) -and $pe.source -is [string] -and $pe.source.StartsWith('./')) {
                    $srcRel = $pe.source.Substring(2).Split('/')
                    if (-not (Test-Path -LiteralPath (Join-Paths (@($repo) + $srcRel)))) { $problems.Add(".claude-plugin/marketplace.json: plugin source '$($pe.source)' does not exist") }
                }
            }
        }
    }

    $buildPath = Join-Path $repo 'build.ps1'
    if (Test-Path $buildPath) {
        $buildText = Read-Text $buildPath
        $cfgAgentKeys = Get-PsMapKeys $buildText 'claudeAgentConfig'
        if ($null -ne $cfgAgentKeys) {
            foreach ($a in $agents) { if ($cfgAgentKeys -notcontains $a) { $problems.Add("build.ps1: `$claudeAgentConfig missing key '$a'") } }
            foreach ($k in $cfgAgentKeys) { if ($agents -notcontains $k) { $problems.Add("build.ps1: `$claudeAgentConfig has orphan key '$k'") } }
        }
        $nonPrincipleSkills = @($skills | Where-Object { -not $_.StartsWith('principle-') })
        $hintSkillKeys = Get-PsMapKeys $buildText 'claudeSkillHints'
        if ($null -ne $hintSkillKeys) {
            foreach ($s in $nonPrincipleSkills) { if ($hintSkillKeys -notcontains $s) { $problems.Add("build.ps1: `$claudeSkillHints missing key '$s'") } }
            foreach ($k in $hintSkillKeys) { if ($nonPrincipleSkills -notcontains $k) { $problems.Add("build.ps1: `$claudeSkillHints has orphan key '$k'") } }
        }
    }

    if ($pluginVersion) {
        $claudeSkillsRoot = Join-Paths @($repo, 'targets', 'claude', 'skills')
        if ((-not $SkipTargetsDiff) -or (Test-Path $claudeSkillsRoot)) {
            foreach ($s in $skills) {
                if ($s.StartsWith('principle-')) { continue }
                $csf = Join-Paths @($claudeSkillsRoot, $s, 'SKILL.md')
                if (-not (Test-Path $csf)) { $problems.Add("targets/claude/skills/$s/SKILL.md: missing"); continue }
                try { if (-not (Read-Frontmatter $csf)['argument-hint']) { $problems.Add("targets/claude/skills/$s/SKILL.md: missing 'argument-hint' (add '$s' to claudeSkillHints in build.ps1)") } }
                catch { $problems.Add("targets/claude/skills/$s/SKILL.md: $($_.Exception.Message)") }
            }
        }
        if (-not $SkipTargetsDiff) {
            $cpj = Read-JsonChecked (Join-Paths @($repo, 'targets', 'claude', '.claude-plugin', 'plugin.json')) 'targets/claude/.claude-plugin/plugin.json'
            if ($cpj -and ($cpj.version -cne $pluginVersion)) { $problems.Add("targets/claude/.claude-plugin/plugin.json: version '$($cpj.version)' differs from plugin.json '$pluginVersion'") }
            foreach ($s in $skills) {
                $yp = Join-Paths @($repo, 'targets', 'codex', 'skills', $s, 'agents', 'openai.yaml')
                if (-not (Test-Path $yp)) { $problems.Add("targets/codex/skills/$s/agents/openai.yaml: missing") }
                elseif ((Read-Text $yp) -notmatch 'allow_implicit_invocation:\s*false') { $problems.Add("targets/codex/skills/$s/agents/openai.yaml: missing 'allow_implicit_invocation: false'") }
            }
        }
        foreach ($rm in @('README.md', 'README.zh-TW.md')) {
            $rp = Join-Path $repo $rm
            if ((Test-Path $rp) -and (-not (Read-Text $rp).Contains("``v$pluginVersion``"))) { $problems.Add("${rm}: missing matching version badge ``v$pluginVersion``") }
        }
    }

    # 7. Internal relative links, skill path pointers, targets/ boundary links, and tool-neutral prose
    $mdChecks = @()
    if (Test-Path $skillsDir) { $mdChecks += @(Get-ChildItem $skillsDir -Recurse -File -Filter '*.md' | Where-Object { $_.FullName -notmatch '[\\/]synced[\\/]' }) }
    if (Test-Path $agentsDir) { $mdChecks += @(Get-ChildItem $agentsDir -File -Filter '*.md') }
    foreach ($subDir in @('docs', 'evals')) { $p = Join-Path $repo $subDir; if (Test-Path $p) { $mdChecks += @(Get-ChildItem $p -Recurse -File -Filter '*.md') } }
    foreach ($rm in @('README.md', 'README.zh-TW.md', 'SCOPE.md', 'GLOSSARY.md')) { $p = Join-Path $repo $rm; if (Test-Path $p) { $mdChecks += Get-Item $p } }

    foreach ($mf in $mdChecks) {
        $txt = Strip-FencedCodeBlocks (Read-Text $mf.FullName)
        $relFile = Get-RelPath $mf.FullName $repo
        foreach ($m in [regex]::Matches($txt, '\[[^\]]+\]\(([^)]+)\)')) {
            $href = $m.Groups[1].Value.Trim()
            if ($href -match '^(https?://|#|mailto:)' -or $href.Contains('<')) { continue }
            $clean = ($href -split '#')[0]; if (-not $clean) { continue }
            $targetPath = Join-Paths (@($mf.DirectoryName) + $clean.Split('/'))
            if (-not (Test-Path -LiteralPath $targetPath)) { $problems.Add("${relFile}: broken relative link '$href'") }
        }
        if ($relFile.StartsWith('skills/')) {
            $skillRoot = Join-Paths @($repo, 'skills', $relFile.Split('/')[1])
            foreach ($m in [regex]::Matches($txt, '`((?:\.\./|playbooks/|references/)[^`]+\.(?:md|py|ps1|json|yaml|yml|txt|sh))`')) {
                $ptr = $m.Groups[1].Value.Trim(); if ($ptr.Contains('<') -or $ptr.Contains('*')) { continue }
                $ptrParts = $ptr.Split('/')
                $fromFile = Join-Paths (@($mf.DirectoryName) + $ptrParts)
                $fromRoot = Join-Paths (@($skillRoot) + $ptrParts)
                if (-not ((Test-Path -LiteralPath $fromFile) -or ((-not $ptr.StartsWith('..')) -and (Test-Path -LiteralPath $fromRoot)))) {
                    $problems.Add("${relFile}: broken path pointer '$ptr'")
                }
            }
            if ($txt -match $versionedSlugRegex) { $problems.Add("${relFile}: ADR 0002 violation - versioned model slug '$($Matches[0])'") }
            if ($txt -match '`self`') { $problems.Add("${relFile}: ambiguous bare ``self`` token (use 'lead' or explicit role name)") }
            if ($txt -match '`read_file`') { $problems.Add("${relFile}: harness-specific tool ``read_file`` (use tool-neutral phrasing)") }
        }
    }

    foreach ($platform in @('claude', 'codex')) {
        $platRoot = Join-Paths @($repo, 'targets', $platform)
        if (-not (Test-Path $platRoot)) { continue }
        $platFull = [IO.Path]::GetFullPath($platRoot).TrimEnd('\', '/')
        $platPrefix = $platFull + [IO.Path]::DirectorySeparatorChar
        foreach ($tmf in (Get-ChildItem $platRoot -Recurse -File -Filter '*.md')) {
            $txt = Strip-FencedCodeBlocks (Read-Text $tmf.FullName)
            $relFile = Get-RelPath $tmf.FullName $repo
            foreach ($m in [regex]::Matches($txt, '\[[^\]]+\]\(([^)]+)\)')) {
                $href = $m.Groups[1].Value.Trim()
                if ($href -match '^(https?://|#|mailto:)' -or $href.Contains('<')) { continue }
                $clean = ($href -split '#')[0]; if (-not $clean) { continue }
                $resolved = [IO.Path]::GetFullPath((Join-Paths (@($tmf.DirectoryName) + $clean.Split('/'))))
                if (-not $resolved.StartsWith($platPrefix, [StringComparison]::OrdinalIgnoreCase)) {
                    $problems.Add("${relFile}: relative link '$href' escapes target bundle root 'targets/$platform/'")
                } elseif (-not (Test-Path -LiteralPath $resolved)) {
                    $problems.Add("${relFile}: broken relative link '$href'")
                }
            }
        }
    }

    # 8. Layered Skill Architecture Boundaries & Zero-Python Fitness Check
    if (Test-Path $skillsDir) {
        foreach ($pyf in (Get-ChildItem $skillsDir -Recurse -File -Filter '*.py' | Sort-Object FullName)) {
            $problems.Add("$(Get-RelPath $pyf.FullName $repo): Zero-Python boundary violation (.py files are forbidden under skills/)")
        }
        foreach ($d in (Get-ChildItem $skillsDir -Directory | Where-Object { $_.Name -ne 'synced' } | Sort-Object Name)) {
            $sName = $d.Name; if ($sName -eq 'corn-mode') { continue }
            foreach ($sub in (Get-ChildItem $d.FullName -Directory)) {
                if ($sName.StartsWith('principle-')) { $problems.Add("skills/${sName}: principle skill must not have subdirectories (found '$($sub.Name)')") }
                elseif ($sub.Name -ne 'references') { $problems.Add("skills/${sName}: forbidden subdirectory '$($sub.Name)' (only 'references' is allowed)") }
            }
        }
    }
    foreach ($mf in $mdChecks) {
        $relFile = Get-RelPath $mf.FullName $repo
        if (-not $relFile.StartsWith('skills/')) { continue }
        $skillName = $relFile.Split('/')[1]
        $parts = Get-FrontmatterAndBody (Read-Text $mf.FullName)
        $scanText = $parts.fm + "`n" + (Strip-FencedCodeBlocks $parts.body)
        if ($skillName -eq 'corn-mode' -or $skillName -eq 'corn-help') {
            if ($relFile.StartsWith('skills/corn-mode/playbooks/')) {
                if ($scanText -match '\.\./SKILL\.md') { $problems.Add("${relFile}: playbook must not reference '../SKILL.md' (no Playbook -> Mode dependency)") }
                if ($scanText -match '(?<![A-Za-z0-9_.-])/(?:corn-stack:)?corn-mode(?![A-Za-z0-9_.-])') { $problems.Add("${relFile}: playbook must not reference '/corn-mode' (no Playbook -> Mode dependency)") }
            }
            continue
        }
        if ($skillName.StartsWith('principle-')) {
            if ($scanText -match '\.\./') { $problems.Add("${relFile}: principle skill must not reference parent paths ('../')") }
            foreach ($other in $skills) {
                if ($other -ne $skillName -and $scanText -match "(?<![A-Za-z0-9_.-])/(?:corn-stack:)?$([regex]::Escape($other))(?![A-Za-z0-9_.-])") {
                    $problems.Add("${relFile}: principle skill must not reference '/$other'")
                }
            }
        } else {
            if ($scanText -match '(?<![A-Za-z0-9_.-])(?:\.\./)?corn-mode/') { $problems.Add("${relFile}: skill must not reference 'corn-mode/' (no Skill -> Mode dependency)") }
            if ($scanText -match '(?<![A-Za-z0-9_.-])playbooks/') { $problems.Add("${relFile}: skill must not reference 'playbooks/' (no Skill -> Playbook dependency)") }
            if ($scanText -match '(?<![A-Za-z0-9_.-])/(?:corn-stack:)?corn-mode(?![A-Za-z0-9_.-])') { $problems.Add("${relFile}: skill must not reference '/corn-mode' (no Skill -> Mode dependency)") }
            foreach ($other in $skills) {
                if ($other -eq $skillName -or $other -eq 'corn-mode' -or $other.StartsWith('principle-')) { continue }
                $esc = [regex]::Escape($other)
                if ($scanText -match "(?<![A-Za-z0-9_.-])\.\./$esc/") { $problems.Add("${relFile}: skill must not reference sibling skill '../$other/'") }
                if ($scanText -match "(?<![A-Za-z0-9_.-])/(?:corn-stack:)?$esc(?![A-Za-z0-9_.-])") { $problems.Add("${relFile}: skill must not reference sibling skill '/$other'") }
            }
        }
    }

    $cornModeSkillPath = Join-Paths @($repo, 'skills', 'corn-mode', 'SKILL.md')
    if (Test-Path $cornModeSkillPath) {
        $cmBody = Strip-FencedCodeBlocks (Read-Text $cornModeSkillPath)
        foreach ($s in $skills) { if ($s -ne 'corn-mode' -and (-not $cmBody.Contains("../$s/SKILL.md"))) { $problems.Add("skills/corn-mode/SKILL.md: missing route/index pointer '../$s/SKILL.md'") } }
        foreach ($pb in $playbookFiles) { if (-not $cmBody.Contains("playbooks/$($pb.Name)")) { $problems.Add("skills/corn-mode/SKILL.md: missing route pointer 'playbooks/$($pb.Name)'") } }
        $inIdx = $false; $foundIdx = $false; $indexed = @{}
        foreach ($line in $cmBody.Split("`n")) {
            if (-not $inIdx) { if ($line -match '^##\s+Principles Index\s*$') { $inIdx = $true; $foundIdx = $true }; continue }
            if ($line -match '^##\s+') { break }
            if ($line -match '^\|\s*\*\*([^*]+)\*\*\s*\|\s*`?\.\./(principle-[a-z0-9-]+)/SKILL\.md`?\s*\|') {
                $rowTitle = $Matches[1].Trim(); $rowSlug = $Matches[2].Trim()
                if ($indexed.ContainsKey($rowSlug)) { $problems.Add("skills/corn-mode/SKILL.md: '## Principles Index' has duplicate entry for '$rowSlug'") } else { $indexed[$rowSlug] = $rowTitle }
                if ($principleSkills -notcontains $rowSlug) { $problems.Add("skills/corn-mode/SKILL.md: '## Principles Index' references unknown principle '$rowSlug'") }
            }
        }
        if (-not $foundIdx) { $problems.Add("skills/corn-mode/SKILL.md: missing '## Principles Index' section") }
        else {
            foreach ($p in $principleSkills) {
                $pParts = Get-FrontmatterAndBody (Read-Text (Join-Paths @($repo, 'skills', $p, 'SKILL.md')))
                $h1 = [regex]::Match($pParts.body, '(?m)^#\s+(.+?)\s*$')
                if (-not $h1.Success) { $problems.Add("skills/$p/SKILL.md: missing H1 title heading"); continue }
                $leafTitle = $h1.Groups[1].Value.Trim()
                if (-not $indexed.ContainsKey($p)) { $problems.Add("skills/corn-mode/SKILL.md: '## Principles Index' missing entry for '../$p/SKILL.md'") }
                elseif ($indexed[$p] -cne $leafTitle) { $problems.Add("skills/corn-mode/SKILL.md: '## Principles Index' title '$($indexed[$p])' for '$p' does not match leaf title '$leafTitle'") }
            }
        }
    }

    $cornHelpSkillPath = Join-Paths @($repo, 'skills', 'corn-help', 'SKILL.md')
    if (Test-Path $cornHelpSkillPath) {
        $chBody = Strip-FencedCodeBlocks (Read-Text $cornHelpSkillPath)
        foreach ($s in $skills) {
            if ($s -ne 'corn-help' -and (-not $s.StartsWith('principle-')) -and (-not $chBody.Contains("../$s/SKILL.md"))) {
                $problems.Add("skills/corn-help/SKILL.md: missing skill pointer '../$s/SKILL.md'")
            }
        }
        foreach ($pb in $playbookFiles) {
            if (-not $chBody.Contains("playbooks/$($pb.Name)")) {
                $problems.Add("skills/corn-help/SKILL.md: missing playbook pointer 'playbooks/$($pb.Name)'")
            }
        }
    }
    $recipesPath = Join-Paths @($repo, 'skills', 'corn-help', 'references', 'recipes.md')
    if (Test-Path $recipesPath) {
        $recBody = Read-Text $recipesPath
        foreach ($s in $skills) {
            if ($s -ne 'corn-help' -and (-not $s.StartsWith('principle-')) -and ($recBody -notmatch ("(?<![A-Za-z0-9_.-])/" + [regex]::Escape($s) + "(?![A-Za-z0-9_.-])"))) {
                $problems.Add("skills/corn-help/references/recipes.md: missing recipe example '/$s'")
            }
        }
    }

    $subagentGuardFiles = @()
    if (Test-Path $skillsDir) { $subagentGuardFiles += @(Get-ChildItem $skillsDir -Recurse -File -Filter '*.md' | Where-Object { $_.FullName -notmatch '[\\/]synced[\\/]' }) }
    $evalsDir = Join-Path $repo 'evals'
    if (Test-Path $evalsDir) {
        $subagentGuardFiles += @(Get-ChildItem $evalsDir -Recurse -File -Filter '*.md')
        foreach ($s in $skills) {
            $evalFile = if ($s -eq 'corn-mode') { 'corn-mode-orchestration.md' } else { "$s.md" }
            if (-not (Test-Path (Join-Path $evalsDir $evalFile))) {
                $problems.Add("evals/: missing paired eval file 'evals/$evalFile' for skill '$s'")
            }
        }
        foreach ($pb in $playbookFiles) {
            $pbEval = "playbook-$($pb.BaseName).md"
            if (-not (Test-Path (Join-Path $evalsDir $pbEval))) {
                $problems.Add("evals/: missing paired eval file 'evals/$pbEval' for playbook '$($pb.Name)'")
            }
        }
    }
    foreach ($gf in ($subagentGuardFiles | Sort-Object FullName)) {
        $relFile = Get-RelPath $gf.FullName $repo
        $scan = Strip-FencedCodeBlocks (Read-Text $gf.FullName)
        $seen = @{}
        foreach ($m in [regex]::Matches($scan, '`(?:checker|builder|explore|audit|worker|search|web-research)`')) {
            $tok = $m.Value
            if (-not $seen.ContainsKey($tok)) {
                $seen[$tok] = $true
                $problems.Add("${relFile}: legacy unprefixed subagent name '$tok' (use 'corn-...')")
            }
        }
    }

    $glossaryPath = Join-Path $repo 'GLOSSARY.md'
    if (Test-Path $glossaryPath) {
        $gText = Read-Text $glossaryPath
        $corpusParts = New-Object System.Collections.Generic.List[string]
        foreach ($cf in $mdChecks) {
            if ($cf.FullName -ne $glossaryPath) { $corpusParts.Add((Read-Text $cf.FullName)) }
        }
        $corpus = $corpusParts -join "`n"
        foreach ($gm in [regex]::Matches($gText, '(?m)^\*\*([^*]+)\*\*:\s*$')) {
            $term = $gm.Groups[1].Value.Trim()
            if (-not [regex]::IsMatch($corpus, [regex]::Escape($term), [System.Text.RegularExpressions.RegexOptions]::IgnoreCase)) {
                $problems.Add("GLOSSARY.md: term '$term' has zero references outside GLOSSARY.md")
            }
        }
    }

    # 9. VCS ignore hygiene: catch unanchored .gitignore rules silently hiding source files
    if ((Get-Command git -ErrorAction SilentlyContinue) -and (Test-Path (Join-Path $repo '.git'))) {
        $prevEapGit = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
        try {
            $ignoredLines = & git -C $repo status --ignored=matching -s -- agents skills evals 2>&1 | ForEach-Object { "$_" }
            if ($LASTEXITCODE -eq 0) {
                foreach ($line in $ignoredLines) {
                    if ($line -match '^!!\s+(.+)$') {
                        $ignPath = $Matches[1].Trim().Trim('"').Replace('\', '/')
                        if ($ignPath -eq 'skills/synced/') { continue }
                        $problems.Add("vcs-ignore: tracked source root has silently ignored path '$ignPath'")
                    }
                }
            }
        } finally { $ErrorActionPreference = $prevEapGit }
    }

    # 10. Optional local Antigravity plugin drift check & strict manifest validation
    if ($CheckLocalPlugin) {
        $pluginDir = if ($LocalPluginRoot) { $LocalPluginRoot } else { Join-Paths @($HOME, '.gemini', 'config', 'plugins', 'corn-stack') }
        if (-not (Test-Path $pluginDir)) {
            $problems.Add("local-plugin: installed bundle not found at '$pluginDir' (install with 'agy plugin install <repo>')")
        } else {
            $srcSnap = Get-PluginBundleSnapshot $repo
            $instSnap = Get-PluginBundleSnapshot $pluginDir
            $drift = @($srcSnap.Keys | Where-Object { -not $instSnap.ContainsKey($_) -or $instSnap[$_] -ne $srcSnap[$_] }) + @($instSnap.Keys | Where-Object { -not $srcSnap.ContainsKey($_) })
            if ($drift.Count -gt 0) {
                $sample = ($drift | Sort-Object | Select-Object -First 5) -join ', '
                $problems.Add("local-plugin: installed bundle is out of sync ($($drift.Count) files differ, e.g. $sample). Reinstall via 'agy plugin uninstall corn-stack' then 'agy plugin install <repo>'.")
            }
        }
        if ((-not $LocalPluginRoot) -and (Get-Command agy -ErrorAction SilentlyContinue)) {
            $prevEapAgy = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
            try {
                $agyOut = & agy plugin validate $repo 2>&1 | ForEach-Object { "$_" }
                if ($LASTEXITCODE -ne 0) {
                    $problems.Add("local-plugin: 'agy plugin validate' failed ($($agyOut -join ' '))")
                }
            } finally { $ErrorActionPreference = $prevEapAgy }
        }
    }

    return @{
        problems = $problems
        agents   = $agents.Count
        skills   = $skills.Count
        playbooks = $playbookFiles.Count
    }
}

function New-CleanFixture([string]$dir) {
    if (Test-Path $dir) { Remove-Item -Recurse -Force $dir }
    New-Item -ItemType Directory -Force $dir | Out-Null
    Write-Utf8Lf (Join-Path $dir 'plugin.json') '{"name":"corn-stack","version":"0.6.0","description":"Fixture stack"}'
    Write-Utf8Lf (Join-Paths @($dir, '.claude-plugin', 'marketplace.json')) '{"name":"corn-stack-marketplace","plugins":[{"name":"corn-stack","version":"0.6.0","source":"./targets/claude","description":"Fixture"}]}'
    Write-Utf8Lf (Join-Path $dir 'README.md') ("# Fixture ``v0.6.0```n`n## Overview`n`n" + '`corn-explore` `/corn-mode` `/corn-help` `/sample-skill` `/principle-alpha` playbooks/build.md')
    Write-Utf8Lf (Join-Path $dir 'README.zh-TW.md') ("# Fixture ``v0.6.0```n`n## Overview`n`n" + '`corn-explore` `/corn-mode` `/corn-help` `/sample-skill` `/principle-alpha` playbooks/build.md')
    Write-Utf8Lf (Join-Path $dir 'build.ps1') @"
`$claudeAgentConfig = @{
    'corn-explore' = @{ tools = 'Read, Grep, Glob, Bash'; disallowedTools = 'Write, Edit, NotebookEdit' }
}
`$claudeSkillHints = @{
    'corn-help'    = "[optional]"
    'corn-mode'    = "[optional]"
    'sample-skill' = "[optional]"
}
"@
    Write-Utf8Lf (Join-Paths @($dir, 'agents', 'corn-explore.md')) @"
---
name: corn-explore
description: "Read-only fixture agent."
subagent: true
mainAgent: false
tools:
  - read_file
  - run_command
---
You never write files.
Do not use shell commands to modify project files (no redirects into project files).
"@
    Write-Utf8Lf (Join-Paths @($dir, 'skills', 'corn-mode', 'SKILL.md')) @"
---
name: corn-mode
description: "Fixture mode router."
disable-model-invocation: true
---
# Corn Mode
- [help](../corn-help/SKILL.md)
- [sample](../sample-skill/SKILL.md)
- [build](playbooks/build.md)

## Principles Index

| Principle | Leaf Skill | Core Rule |
|---|---|---|
| **Alpha Principle** | ``../principle-alpha/SKILL.md`` | Core rule. |
"@
    Write-Utf8Lf (Join-Paths @($dir, 'skills', 'corn-mode', 'playbooks', 'build.md')) "# Build Playbook"
    Write-Utf8Lf (Join-Paths @($dir, 'skills', 'corn-help', 'SKILL.md')) @"
---
name: corn-help
description: "Fixture help guide."
disable-model-invocation: true
---
# Corn Help
- [mode](../corn-mode/SKILL.md)
- [sample](../sample-skill/SKILL.md)
- [build](../corn-mode/playbooks/build.md)
"@
    Write-Utf8Lf (Join-Paths @($dir, 'skills', 'corn-help', 'references', 'recipes.md')) @"
# Recipes
- ``/corn-mode``
- ``/sample-skill``
"@
    Write-Utf8Lf (Join-Paths @($dir, 'skills', 'sample-skill', 'SKILL.md')) @"
---
name: sample-skill
description: "Fixture standalone skill."
disable-model-invocation: true
---
# Sample Skill
Clean standalone body.
"@
    Write-Utf8Lf (Join-Paths @($dir, 'skills', 'principle-alpha', 'SKILL.md')) @"
---
name: principle-alpha
description: "Fixture leaf principle."
disable-model-invocation: true
---
# Alpha Principle
Leaf axiom.
"@
    foreach ($s in @('corn-mode', 'corn-help', 'sample-skill')) {
        Write-Utf8Lf (Join-Paths @($dir, 'targets', 'claude', 'skills', $s, 'SKILL.md')) @"
---
name: $s
description: "Built skill."
argument-hint: "[optional]"
disable-model-invocation: true
---
# $s
"@
        Write-Utf8Lf (Join-Paths @($dir, 'targets', 'codex', 'skills', $s, 'agents', 'openai.yaml')) "policy:`n  allow_implicit_invocation: false"
    }
    Write-Utf8Lf (Join-Paths @($dir, 'targets', 'claude', '.claude-plugin', 'plugin.json')) '{"name":"corn-stack","version":"0.6.0"}'
}

function Invoke-SelfTest {
    $fx = Join-Path ([IO.Path]::GetTempPath()) ("corn_stack_selftest_" + [Guid]::NewGuid().ToString('N'))
    $failures = New-Object System.Collections.Generic.List[string]
    try {
        New-CleanFixture $fx
        $clean = Invoke-RepoCheck -repo $fx -SkipTargetsDiff
        if ($clean.problems.Count -ne 0) {
            $failures.Add("Clean fixture failed unexpectedly: $($clean.problems -join '; ')")
        } else {
            Write-Host '[PASS] clean synthetic fixture'
        }

        $cases = @(
            @{ name = 'zero-python-under-skills'; expect = 'Zero-Python boundary violation'; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'skills', 'sample-skill', 'helper.py')) 'print(1)' } },
            @{ name = 'skill-to-mode-upward-link'; expect = 'Skill -> Mode'; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'skills', 'sample-skill', 'SKILL.md')) "---`nname: sample-skill`ndescription: `"Fixture.`"`ndisable-model-invocation: true`n---`nSee ../corn-mode/SKILL.md" } },
            @{ name = 'sibling-skill-cross-link'; expect = 'sibling skill'; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'skills', 'sample-skill', 'SKILL.md')) "---`nname: sample-skill`ndescription: `"Fixture.`"`ndisable-model-invocation: true`n---`nSee /corn-help" } },
            @{ name = 'missing-explicit-invocation'; expect = 'disable-model-invocation must be true'; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'skills', 'sample-skill', 'SKILL.md')) "---`nname: sample-skill`ndescription: `"Fixture.`"`n---`n# Sample" } },
            @{ name = 'agent-pinned-model'; expect = "must not pin 'model:'"; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'agents', 'corn-explore.md')) "---`nname: corn-explore`ndescription: `"Fixture.`"`nmodel: sonnet`nsubagent: true`nmainAgent: false`ntools:`n  - read_file`n---`nDo not use shell commands to modify project files" } },
            @{ name = 'versioned-model-slug'; expect = 'versioned model slug'; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'skills', 'sample-skill', 'SKILL.md')) "---`nname: sample-skill`ndescription: `"Fixture.`"`ndisable-model-invocation: true`n---`nUse claude-opus-4-6 here." } },
            @{ name = 'unquoted-yaml-colon'; expect = "contains ': '"; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'skills', 'sample-skill', 'SKILL.md')) "---`nname: sample-skill`ndescription: Bad: unquoted value`ndisable-model-invocation: true`n---`n# Sample" } },
            @{ name = 'duplicate-yaml-key'; expect = 'duplicate frontmatter key'; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'skills', 'sample-skill', 'SKILL.md')) "---`nname: sample-skill`ndescription: `"One.`"`ndescription: `"Two.`"`ndisable-model-invocation: true`n---`n# Sample" } },
            @{ name = 'broken-target-link'; expect = 'broken relative link'; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'targets', 'claude', 'skills', 'corn-help', 'SKILL.md')) "---`nname: corn-help`ndescription: `"Built.`"`nargument-hint: `"[optional]`"`ndisable-model-invocation: true`n---`nSee [readme](../../README.md)" } },
            @{ name = 'escaping-target-link'; expect = 'escapes target bundle root'; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'targets', 'claude', 'skills', 'corn-help', 'SKILL.md')) "---`nname: corn-help`ndescription: `"Built.`"`nargument-hint: `"[optional]`"`ndisable-model-invocation: true`n---`nSee [readme](../../../README.md)" } },
            @{ name = 'crlf-line-endings'; expect = 'contains CRLF'; mutate = { param($d) [IO.File]::WriteAllBytes((Join-Paths @($d, 'skills', 'sample-skill', 'SKILL.md')), $utf8.GetBytes("---`r`nname: sample-skill`r`ndescription: `"Fixture.`"`r`ndisable-model-invocation: true`r`n---`r`n# Sample`r`n")) } },
            @{ name = 'missing-readonly-shell-ban'; expect = 'missing shell mutation ban'; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'agents', 'corn-explore.md')) "---`nname: corn-explore`ndescription: `"Fixture.`"`nsubagent: true`nmainAgent: false`ntools:`n  - read_file`n---`nRead-only." } },
            @{ name = 'principles-index-mismatch'; expect = 'does not match leaf title'; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'skills', 'principle-alpha', 'SKILL.md')) "---`nname: principle-alpha`ndescription: `"Fixture.`"`ndisable-model-invocation: true`n---`n# Renamed Principle" } },
            @{ name = 'build-map-orphan-key'; expect = 'orphan key'; mutate = { param($d) Write-Utf8Lf (Join-Path $d 'build.ps1') "`$claudeAgentConfig = @{`n    'corn-explore' = @{}`n}`n`$claudeSkillHints = @{`n    'corn-help' = `"[x]`"`n    'corn-mode' = `"[x]`"`n    'sample-skill' = `"[x]`"`n    'ghost-skill' = `"[x]`"`n}" } },
            @{ name = 'redundant-use-only-when'; expect = 'Use only when'; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'skills', 'sample-skill', 'SKILL.md')) "---`nname: sample-skill`ndescription: `"Fixture. Use only when the user types /sample-skill.`"`ndisable-model-invocation: true`n---`n# Sample" } },
            @{ name = 'skill-size-ratchet'; expect = 'Information Hierarchy ratchet'; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'skills', 'principle-alpha', 'SKILL.md')) ("---`nname: principle-alpha`ndescription: `"Fixture.`"`ndisable-model-invocation: true`n---`n# Alpha Principle`n" + ('x' * 2000)) } },
            @{ name = 'readme-heading-asymmetry'; expect = 'README symmetry'; mutate = { param($d) Write-Utf8Lf (Join-Path $d 'README.zh-TW.md') ("# Fixture ``v0.6.0```n`n## One`n`n## Two`n`n" + '`corn-explore` `/corn-mode` `/corn-help` `/sample-skill` `/principle-alpha` playbooks/build.md') } },
            @{ name = 'missing-eval-coverage'; expect = 'missing paired eval file'; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'evals', 'corn-mode-orchestration.md')) '# Eval' } },
            @{ name = 'dead-glossary-term'; expect = 'zero references outside GLOSSARY.md'; mutate = { param($d) Write-Utf8Lf (Join-Path $d 'GLOSSARY.md') "# Glossary`n`n**Ghost Concept**:`nNever referenced anywhere." } },
            @{ name = 'readme-zh-tw-banned-term'; expect = "forbidden zh-TW term/punctuation 'zhenxiang-laiyuan'"; mutate = { param($d) $t = Read-Text (Join-Path $d 'README.zh-TW.md'); Write-Utf8Lf (Join-Path $d 'README.zh-TW.md') ($t + "`n" + ([string][char]0x771f + [char]0x76f8 + [char]0x4f86 + [char]0x6e90)) } },
            @{ name = 'readme-zh-tw-em-dash'; expect = "forbidden zh-TW term/punctuation 'em-dash (U+2014)'"; mutate = { param($d) $t = Read-Text (Join-Path $d 'README.zh-TW.md'); Write-Utf8Lf (Join-Path $d 'README.zh-TW.md') ($t + "`nA " + ([string][char]0x2014) + " B") } },
            @{ name = 'missing-recipes-skill'; expect = "missing recipe example '/sample-skill'"; mutate = { param($d) Write-Utf8Lf (Join-Paths @($d, 'skills', 'corn-help', 'references', 'recipes.md')) "# Recipes`n- ``/corn-mode``" } }
        )

        foreach ($c in $cases) {
            New-CleanFixture $fx
            & $c.mutate $fx
            $res = Invoke-RepoCheck -repo $fx -SkipTargetsDiff
            $hit = @($res.problems | Where-Object { $_.Contains($c.expect) }).Count -gt 0
            if ($hit) {
                Write-Host "[RED->CAUGHT] $($c.name)"
            } else {
                $failures.Add("Mutation '$($c.name)' was NOT caught (expected '$($c.expect)'; got: $($res.problems -join '; '))")
            }
        }

        $pluginFx = Join-Path ([IO.Path]::GetTempPath()) ("corn_stack_pluginfx_" + [Guid]::NewGuid().ToString('N'))
        try {
            New-CleanFixture $fx
            New-CleanFixture $pluginFx
            Write-Utf8Lf (Join-Path $pluginFx 'plugin.json') '{"name":"corn-stack","version":"0.5.9","description":"Stale"}'
            $res = Invoke-RepoCheck -repo $fx -SkipTargetsDiff -CheckLocalPlugin -LocalPluginRoot $pluginFx
            if (@($res.problems | Where-Object { $_.Contains('local-plugin: installed bundle is out of sync') }).Count -gt 0) {
                Write-Host '[RED->CAUGHT] local-plugin-drift'
            } else {
                $failures.Add("Mutation 'local-plugin-drift' was NOT caught (got: $($res.problems -join '; '))")
            }
        } finally {
            if (Test-Path $pluginFx) { Remove-Item -Recurse -Force $pluginFx -ErrorAction SilentlyContinue }
        }
    } finally {
        if (Test-Path $fx) { Remove-Item -Recurse -Force $fx -ErrorAction SilentlyContinue }
    }

    if ($failures.Count -eq 0) {
        Write-Host "SELFTEST PASS (1 clean + $($cases.Count + 1) negative mutations caught)"
        exit 0
    }
    $failures | ForEach-Object { Write-Host "  FAIL: $_" }
    Write-Host "SELFTEST FAIL ($($failures.Count) failures)"
    exit 1
}

if ($SelfTest) { Invoke-SelfTest }

$repo = if ($RepoRoot) { [IO.Path]::GetFullPath($RepoRoot) } else { $PSScriptRoot }
$result = Invoke-RepoCheck -repo $repo -SkipTargetsDiff:$SkipTargetsDiff -CheckLocalPlugin:$CheckLocalPlugin
Write-Host "Checked $($result.agents) shared agents, $($result.skills) shared skills, $($result.playbooks) playbooks."
if ($result.problems.Count -eq 0) { Write-Host 'PASS'; exit 0 }
$result.problems | ForEach-Object { Write-Host "  $_" }
Write-Host "FAIL ($($result.problems.Count) problems)"
exit 1
