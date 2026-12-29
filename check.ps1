# Check that the repo is consistent before a commit (Zero-Python validator).
# Checks:
#   1. Shared Antigravity agents (agents/*.md): name, description, subagent/mainAgent, valid tools.
#   2. Shared skills (skills/*/SKILL.md): name, description <= 1024 with 'Use only when',
#      disable-model-invocation: true, corn-mode description <= 400 without sibling slash skills.
#   3. README.md and README.zh-TW.md list every agent (`name`) and skill (`/name`).
#   4. build.ps1 -OutDir <temp> produces no diff in targets\ (honors -SkipTargetsDiff).
#   5. All .ps1 files (excluding .git, targets, local-backups) are ASCII-only, and tracked source
#      text files use LF line endings.
#   6. Manifests (plugin.json, .claude-plugin/marketplace.json, targets/), versions, README badges,
#      Claude argument-hint on non-principle skills, Codex allow_implicit_invocation: false.
#   7. Relative Markdown links and skill path pointers exist (ignoring fenced code blocks).
#   8. Layered skill architecture boundaries & Zero-Python fitness check (zero .py under skills/,
#      directory hygiene, one-way deps, corn-mode/corn-help coverage, Principles Index title parity,
#      legacy unprefixed subagent name guard).
#   9. VCS ignore hygiene on agents/, skills/, docs/, and evals/.
# Usage: powershell -ExecutionPolicy Bypass -File .\check.ps1 [-RepoRoot <path>] [-SkipTargetsDiff]
# (Kept ASCII-only so Windows PowerShell 5.1 parses it under any code page.)

param([string]$RepoRoot = '', [switch]$SkipTargetsDiff)

$ErrorActionPreference = 'Stop'
$repo = if ($RepoRoot) { [IO.Path]::GetFullPath($RepoRoot) } else { $PSScriptRoot }
$utf8 = New-Object Text.UTF8Encoding($false)
$problems = New-Object System.Collections.Generic.List[string]
$validAgyTools = @('read_file', 'edit_file', 'write_file', 'run_command', 'manage_task', 'search_web')

function Read-Text([string]$path) { return [IO.File]::ReadAllText($path, $utf8).Replace("`r`n", "`n") }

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
    if ($end -lt 0) { return $fm }
    $listKey = $null
    foreach ($line in $t.Substring(4, $end - 4).Split("`n")) {
        if ($line -match '^\s*-\s+(.*)$' -and $listKey) { $fm[$listKey] += @(Unquote-Yaml $Matches[1]) }
        elseif ($line -match '^([A-Za-z][\w-]*):\s*(.*)$') {
            $k = $Matches[1]; $v = $Matches[2].Trim()
            if ($v -eq '') { $fm[$k] = @(); $listKey = $k } else { $fm[$k] = Unquote-Yaml $v; $listKey = $null }
        } elseif ($line.Trim()) { throw "$path has unparseable frontmatter line: $line" }
    }
    return $fm
}

function Read-Json([string]$path, [string]$label) {
    if (-not (Test-Path $path)) { $problems.Add("${label}: missing"); return $null }
    try { return (Read-Text $path) | ConvertFrom-Json }
    catch { $problems.Add("${label}: invalid JSON ($($_.Exception.Message))"); return $null }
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
    $full = (Resolve-Path $dir).Path.TrimEnd('\')
    foreach ($f in (Get-ChildItem $full -Recurse -File | Sort-Object FullName)) { $map[$f.FullName.Substring($full.Length + 1)] = (Get-FileHash $f.FullName).Hash }
    return $map
}

# 1. Shared Antigravity Agents
$agents = @()
foreach ($f in (Get-ChildItem (Join-Path $repo 'agents') -Filter '*.md' | Sort-Object Name)) {
    try { $fm = Read-Frontmatter $f.FullName } catch { $problems.Add("agents/$($f.Name): $($_.Exception.Message)"); continue }
    if (-not $fm['name'] -or -not $fm['description']) { $problems.Add("agents/$($f.Name): needs name and description"); continue }
    if ($fm['name'] -cne $f.BaseName) { $problems.Add("agents/$($f.Name): name '$($fm['name'])' differs from the file name") }
    if ($fm['name'] -cnotmatch '^[a-z0-9_-]+$') { $problems.Add("agents/$($f.Name): name must be lowercase letters, digits, - or _") }
    if ($fm['subagent'] -ne 'true') { $problems.Add("agents/$($f.Name): subagent must be true") }
    if ($fm['mainAgent'] -ne 'false') { $problems.Add("agents/$($f.Name): mainAgent must be false") }
    if (-not $fm['tools'] -or $fm['tools'].Count -eq 0) { $problems.Add("agents/$($f.Name): tools list is missing or empty") }
    else { foreach ($tool in $fm['tools']) { if ($validAgyTools -notcontains $tool) { $problems.Add("agents/$($f.Name): unknown Antigravity tool '$tool'") } } }
    $agents += $fm['name']
}

# 2. Shared Skills
$skills = @()
foreach ($d in (Get-ChildItem (Join-Path $repo 'skills') -Directory | Where-Object { $_.Name -ne 'synced' } | Sort-Object Name)) {
    $file = Join-Path $d.FullName 'SKILL.md'
    if (-not (Test-Path $file)) { $problems.Add("skills/$($d.Name): no SKILL.md"); continue }
    try { $fm = Read-Frontmatter $file } catch { $problems.Add("skills/$($d.Name)/SKILL.md: $($_.Exception.Message)"); continue }
    if ($fm['name'] -cne $d.Name) { $problems.Add("skills/$($d.Name)/SKILL.md: name '$($fm['name'])' differs from the folder name") }
    if (-not $fm['description']) { $problems.Add("skills/$($d.Name)/SKILL.md: no description") }
    elseif ($fm['description'].Length -gt 1024) { $problems.Add("skills/$($d.Name)/SKILL.md: description exceeds 1024 chars") }
    elseif ($fm['description'] -notmatch 'Use only when') { $problems.Add("skills/$($d.Name)/SKILL.md: description should say 'Use only when ...'") }
    if ($d.Name -eq 'corn-mode' -and $fm['description']) {
        if ($fm['description'].Length -gt 400) { $problems.Add("skills/corn-mode/SKILL.md: description exceeds 400 chars ($($fm['description'].Length))") }
        foreach ($sm in [regex]::Matches($fm['description'], '(?<![A-Za-z0-9_.-])/(?:corn-stack:)?([a-z0-9-]+)(?![A-Za-z0-9_:-])')) {
            if ($sm.Groups[1].Value -cne 'corn-mode') { $problems.Add("skills/corn-mode/SKILL.md: description must not enumerate '/$($sm.Groups[1].Value)'") }
        }
    }
    if ($fm['disable-model-invocation'] -ne 'true') { $problems.Add("skills/$($d.Name)/SKILL.md: disable-model-invocation must be true") }
    $skills += $d.Name
}
$principleSkills = @($skills | Where-Object { $_.StartsWith('principle-') })
$playbooksDir = Join-Path $repo 'skills\corn-mode\playbooks'
$playbookFiles = if (Test-Path $playbooksDir) { @(Get-ChildItem $playbooksDir -File -Filter '*.md' | Sort-Object Name) } else { @() }

# 3. READMEs (every agent and skill listed; no brittle hardcoded count checks)
foreach ($rm in @('README.md', 'README.zh-TW.md')) {
    $path = Join-Path $repo $rm
    if (-not (Test-Path $path)) { $problems.Add("${rm}: missing"); continue }
    $t = Read-Text $path
    foreach ($a in $agents) { if (-not $t.Contains("``$a``")) { $problems.Add("${rm}: agent $a is not listed") } }
    foreach ($s in $skills) { if (-not $t.Contains("``/$s``")) { $problems.Add("${rm}: skill /$s is not listed") } }
}

# 4. targets\ is up to date with build.ps1 (non-mutating: builds into a temp dir and diffs)
if (-not $SkipTargetsDiff) {
    $tempOut = Join-Path ([IO.Path]::GetTempPath()) ("corn_stack_check_" + [Guid]::NewGuid().ToString('N'))
    try {
        $before = Get-TreeSnapshot (Join-Path $repo 'targets')
        & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $repo 'build.ps1') -OutDir $tempOut | Out-Null
        if ($LASTEXITCODE -ne 0) { $problems.Add("build.ps1 failed (exit code $LASTEXITCODE)") }
        else {
            $after = Get-TreeSnapshot $tempOut
            $diffFiles = @($after.Keys | Where-Object { -not $before.ContainsKey($_) -or $before[$_] -ne $after[$_] }) + @($before.Keys | Where-Object { -not $after.ContainsKey($_) })
            if ($diffFiles.Count -gt 0) {
                $sample = ($diffFiles | Sort-Object | Select-Object -First 5) -join ', '
                $problems.Add("targets\ is out of date ($($diffFiles.Count) files differ, e.g. $sample). Run .\build.ps1 and re-run check.ps1.")
            }
        }
    } finally { if (Test-Path $tempOut) { Remove-Item -Recurse -Force $tempOut -ErrorAction SilentlyContinue } }
}

# 5. ASCII-only PowerShell scripts and LF line endings on tracked source text files
foreach ($f in (Get-ChildItem $repo -Recurse -File -Filter '*.ps1' | Where-Object { $_.FullName -notmatch '\\(?:\.git|targets|local-backups)\\' })) {
    $bad = @([IO.File]::ReadAllBytes($f.FullName) | Where-Object { $_ -gt 127 }).Count
    if ($bad -gt 0) { $problems.Add("$($f.FullName.Substring($repo.Length + 1).Replace('\', '/')): $bad non-ASCII bytes") }
}
$lfFiles = New-Object System.Collections.Generic.List[IO.FileInfo]
foreach ($sub in @('agents', 'skills', 'docs', 'evals')) {
    $subPath = Join-Path $repo $sub
    if (Test-Path $subPath) {
        foreach ($f in (Get-ChildItem $subPath -Recurse -File | Where-Object { $_.Extension -in '.md', '.json', '.yaml', '.yml' -and $_.FullName -notmatch '\\(?:synced|targets|local-backups|\.git)\\' })) {
            $lfFiles.Add($f)
        }
    }
}
foreach ($f in (Get-ChildItem $repo -File | Where-Object { $_.Extension -in '.ps1', '.json' -or $_.Name -in 'README.md', 'README.zh-TW.md', 'GLOSSARY.md' })) {
    $lfFiles.Add($f)
}
foreach ($f in ($lfFiles | Sort-Object FullName -Unique)) {
    if ([IO.File]::ReadAllBytes($f.FullName) -contains 13) {
        $rel = $f.FullName.Substring($repo.Length + 1).Replace('\', '/')
        $problems.Add("${rel}: contains CRLF (expected LF per .gitattributes)")
    }
}

# 6. Manifests (plugin.json, .claude-plugin/marketplace.json, targets/), versions, and README badges
$pluginVersion = $null
$pj = Read-Json (Join-Path $repo 'plugin.json') 'plugin.json'
if ($pj) {
    if (-not $pj.name -or ($pj.name -cnotmatch '^[a-z0-9_-]+$')) { $problems.Add('plugin.json: name must be lowercase letters, digits, - or _') }
    if (-not $pj.version -or ($pj.version -cnotmatch '^\d+\.\d+\.\d+$')) { $problems.Add('plugin.json: version must be semver (MAJOR.MINOR.PATCH)') }
    else { $pluginVersion = $pj.version }
    if ($pj.description -and ([string]$pj.description).Length -gt 400) { $problems.Add("plugin.json: description exceeds 400 chars ($([string]$pj.description).Length)") }
}

$mj = Read-Json (Join-Path $repo '.claude-plugin\marketplace.json') '.claude-plugin/marketplace.json'
if ($mj) {
    if (-not $mj.name -or -not $mj.plugins -or $mj.plugins.Count -eq 0) { $problems.Add('.claude-plugin/marketplace.json: needs name and at least one plugin entry') }
    else {
        foreach ($pe in $mj.plugins) {
            if ($pluginVersion -and ($pe.version -cne $pluginVersion)) { $problems.Add(".claude-plugin/marketplace.json: plugin '$($pe.name)' version '$($pe.version)' differs from plugin.json '$pluginVersion'") }
            if ($pe.description -and ([string]$pe.description).Length -gt 400) { $problems.Add(".claude-plugin/marketplace.json: plugin '$($pe.name)' description exceeds 400 chars ($([string]$pe.description).Length)") }
            if ((-not $SkipTargetsDiff) -and $pe.source -is [string] -and $pe.source.StartsWith('./')) {
                if (-not (Test-Path -LiteralPath (Join-Path $repo ($pe.source.Substring(2).Replace('/', '\'))))) { $problems.Add(".claude-plugin/marketplace.json: plugin source '$($pe.source)' does not exist") }
            }
        }
    }
}

if ($pluginVersion) {
    if ((-not $SkipTargetsDiff) -or (Test-Path (Join-Path $repo 'targets\claude\skills'))) {
        foreach ($s in $skills) {
            if ($s.StartsWith('principle-')) { continue }
            $csf = Join-Path $repo "targets\claude\skills\$s\SKILL.md"
            if (-not (Test-Path $csf)) { $problems.Add("targets/claude/skills/$s/SKILL.md: missing"); continue }
            try { if (-not (Read-Frontmatter $csf)['argument-hint']) { $problems.Add("targets/claude/skills/$s/SKILL.md: missing 'argument-hint' (add '$s' to claudeSkillHints in build.ps1)") } }
            catch { $problems.Add("targets/claude/skills/$s/SKILL.md: $($_.Exception.Message)") }
        }
    }
    if (-not $SkipTargetsDiff) {
        $cpj = Read-Json (Join-Path $repo 'targets\claude\.claude-plugin\plugin.json') 'targets/claude/.claude-plugin/plugin.json'
        if ($cpj -and ($cpj.version -cne $pluginVersion)) { $problems.Add("targets/claude/.claude-plugin/plugin.json: version '$($cpj.version)' differs from plugin.json '$pluginVersion'") }
        foreach ($s in $skills) {
            $yp = Join-Path $repo "targets\codex\skills\$s\agents\openai.yaml"
            if (-not (Test-Path $yp)) { $problems.Add("targets/codex/skills/$s/agents/openai.yaml: missing") }
            elseif ((Read-Text $yp) -notmatch 'allow_implicit_invocation:\s*false') { $problems.Add("targets/codex/skills/$s/agents/openai.yaml: missing 'allow_implicit_invocation: false'") }
        }
    }
    foreach ($rm in @('README.md', 'README.zh-TW.md')) {
        $rp = Join-Path $repo $rm
        if ((Test-Path $rp) -and (-not (Read-Text $rp).Contains("``v$pluginVersion``"))) { $problems.Add("${rm}: missing matching version badge ``v$pluginVersion``") }
    }
}

# 7. Internal relative links and skill path pointers (ignoring fenced code blocks)
$mdChecks = @(Get-ChildItem (Join-Path $repo 'skills') -Recurse -File -Filter '*.md' | Where-Object { $_.FullName -notmatch '\\synced\\' })
$mdChecks += @(Get-ChildItem (Join-Path $repo 'agents') -File -Filter '*.md')
foreach ($subDir in @('docs', 'evals')) { $p = Join-Path $repo $subDir; if (Test-Path $p) { $mdChecks += @(Get-ChildItem $p -Recurse -File -Filter '*.md') } }
foreach ($rm in @('README.md', 'README.zh-TW.md')) { $p = Join-Path $repo $rm; if (Test-Path $p) { $mdChecks += Get-Item $p } }
foreach ($mf in $mdChecks) {
    $txt = Strip-FencedCodeBlocks (Read-Text $mf.FullName)
    $relFile = $mf.FullName.Substring($repo.Length + 1).Replace('\', '/')
    foreach ($m in [regex]::Matches($txt, '\[[^\]]+\]\(([^)]+)\)')) {
        $href = $m.Groups[1].Value.Trim()
        if ($href -match '^(https?://|#|mailto:)' -or $href.Contains('<')) { continue }
        $clean = ($href -split '#')[0]; if (-not $clean) { continue }
        if (-not (Test-Path -LiteralPath (Join-Path $mf.DirectoryName ($clean.Replace('/', '\'))))) { $problems.Add("${relFile}: broken relative link '$href'") }
    }
    if ($relFile.StartsWith('skills/')) {
        $skillRoot = Join-Path (Join-Path $repo 'skills') ($relFile.Split('/')[1])
        foreach ($m in [regex]::Matches($txt, '`((?:\.\./|playbooks/|references/)[^`]+\.(?:md|py|ps1|json|yaml|yml|txt|sh))`')) {
            $ptr = $m.Groups[1].Value.Trim(); if ($ptr.Contains('<') -or $ptr.Contains('*')) { continue }
            $winPtr = $ptr.Replace('/', '\')
            if (-not ((Test-Path -LiteralPath (Join-Path $mf.DirectoryName $winPtr)) -or ((-not $ptr.StartsWith('..')) -and (Test-Path -LiteralPath (Join-Path $skillRoot $winPtr))))) {
                $problems.Add("${relFile}: broken path pointer '$ptr'")
            }
        }
    }
}

# 8. Layered Skill Architecture Boundaries & Zero-Python Fitness Check
foreach ($pyf in (Get-ChildItem (Join-Path $repo 'skills') -Recurse -File -Filter '*.py' | Sort-Object FullName)) {
    $problems.Add("$($pyf.FullName.Substring($repo.Length + 1).Replace('\', '/')): Zero-Python boundary violation (.py files are forbidden under skills/)")
}
foreach ($d in (Get-ChildItem (Join-Path $repo 'skills') -Directory | Where-Object { $_.Name -ne 'synced' } | Sort-Object Name)) {
    $sName = $d.Name; if ($sName -eq 'corn-mode') { continue }
    foreach ($sub in (Get-ChildItem $d.FullName -Directory)) {
        if ($sName.StartsWith('principle-')) { $problems.Add("skills/${sName}: principle skill must not have subdirectories (found '$($sub.Name)')") }
        elseif ($sub.Name -ne 'references') { $problems.Add("skills/${sName}: forbidden subdirectory '$($sub.Name)' (only 'references' is allowed)") }
    }
}
foreach ($mf in $mdChecks) {
    $relFile = $mf.FullName.Substring($repo.Length + 1).Replace('\', '/')
    if (-not $relFile.StartsWith('skills/')) { continue }
    $skillName = $relFile.Split('/')[1]; $txt = Read-Text $mf.FullName; $fmText = ''; $bodyText = $txt
    if ($txt.StartsWith("---`n")) { $fmEnd = $txt.IndexOf("`n---`n", 4); if ($fmEnd -ge 0) { $fmText = $txt.Substring(4, $fmEnd - 4); $bodyText = $txt.Substring($fmEnd + 5) } }
    $scanText = $fmText + "`n" + (Strip-FencedCodeBlocks $bodyText)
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

$cornModeSkillPath = Join-Path $repo 'skills\corn-mode\SKILL.md'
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
            $pText = Read-Text (Join-Path $repo "skills\$p\SKILL.md"); $pBody = $pText
            if ($pText.StartsWith("---`n")) { $pEnd = $pText.IndexOf("`n---`n", 4); if ($pEnd -ge 0) { $pBody = $pText.Substring($pEnd + 5) } }
            $h1 = [regex]::Match($pBody, '(?m)^#\s+(.+?)\s*$')
            if (-not $h1.Success) { $problems.Add("skills/$p/SKILL.md: missing H1 title heading"); continue }
            $leafTitle = $h1.Groups[1].Value.Trim()
            if (-not $indexed.ContainsKey($p)) { $problems.Add("skills/corn-mode/SKILL.md: '## Principles Index' missing entry for '../$p/SKILL.md'") }
            elseif ($indexed[$p] -cne $leafTitle) { $problems.Add("skills/corn-mode/SKILL.md: '## Principles Index' title '$($indexed[$p])' for '$p' does not match leaf title '$leafTitle'") }
        }
    }
}

$cornHelpSkillPath = Join-Path $repo 'skills\corn-help\SKILL.md'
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

$subagentGuardFiles = @(Get-ChildItem (Join-Path $repo 'skills') -Recurse -File -Filter '*.md' | Where-Object { $_.FullName -notmatch '\\synced\\' })
$evalsDir = Join-Path $repo 'evals'
if (Test-Path $evalsDir) { $subagentGuardFiles += @(Get-ChildItem $evalsDir -Recurse -File -Filter '*.md') }
foreach ($gf in ($subagentGuardFiles | Sort-Object FullName)) {
    $relFile = $gf.FullName.Substring($repo.Length + 1).Replace('\', '/')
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

# 9. VCS ignore hygiene: catch unanchored .gitignore rules silently hiding source files
if ((Get-Command git -ErrorAction SilentlyContinue) -and (Test-Path (Join-Path $repo '.git'))) {
    $prevEapGit = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    try {
        $ignoredLines = & git -C $repo status --ignored=matching -s -- agents skills docs evals 2>&1 | ForEach-Object { "$_" }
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

Write-Host "Checked $($agents.Count) shared agents, $($skills.Count) shared skills, $($playbookFiles.Count) playbooks."
if ($problems.Count -eq 0) { Write-Host 'PASS'; exit 0 }
$problems | ForEach-Object { Write-Host "  $_" }
Write-Host "FAIL ($($problems.Count) problems)"
exit 1
