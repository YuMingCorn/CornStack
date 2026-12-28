# Check that the repo is consistent before a commit.
# Checks:
#   1. Each agent in agents\: lowercase name equals file name, description is set,
#      subagent is true, mainAgent is false, and tools use valid Antigravity tool names.
#   2. Each skill in skills\: name equals folder name, description is set (<= 1024 chars),
#      disable-model-invocation is true, and description asks for manual invocation.
#   3. Both READMEs list every agent as `name` and every skill as `/name`, and
#      the agent and skill counts in them are right.
#   4. Running build.ps1 into a temp dir produces no diff in targets\ (non-mutating check).
#   5. All .ps1 files in the repo (excluding .git, targets\, and local-backups\) contain ASCII characters only.
#   6. plugin.json, targets\claude\.claude-plugin\plugin.json, and .claude-plugin\marketplace.json are valid and match version;
#      targets\claude\skills\<name>\SKILL.md sets argument-hint on every non-principle skill;
#      targets\codex\skills\<name>\agents\openai.yaml enforces allow_implicit_invocation: false.
#   7. Relative markdown links and skill path pointers under agents\, skills\, docs\, evals\, and READMEs exist (skipping fenced code blocks).
#   8. Layered skill architecture boundaries: directory hygiene, one-way dependencies, corn-mode coverage,
#      section-scoped Principles Index title parity, and per-layer count parity across manifests and READMEs.
#   9. Closed-loop Python verification: ast.parse syntax check scripts, run tests\ via unittest, and self-audit tests\ with audit_test_slop.py --strict.
#  10. Diagram parity (docs/diagrams/skills-arch.{md,html}), docs/roadmap.md standalone skill coverage, and evals/ ratchet.
#  11. VCS ignore hygiene: ensure no unexpected files under agents\, skills\, tests\, docs\, or evals\ are silently hidden by .gitignore.
# Usage: powershell -ExecutionPolicy Bypass -File .\check.ps1 [-RepoRoot <path>] [-SkipTargetsDiff]
# Exit code 0 when all checks pass, 1 otherwise.
# (Kept ASCII-only so Windows PowerShell 5.1 parses it under any code page.)

param(
    [string]$RepoRoot = '',
    [switch]$SkipTargetsDiff
)

$ErrorActionPreference = 'Stop'
$repo = if ($RepoRoot) { [IO.Path]::GetFullPath($RepoRoot) } else { $PSScriptRoot }
$utf8 = New-Object Text.UTF8Encoding($false)
$problems = New-Object System.Collections.Generic.List[string]
$validAgyTools = @('read_file', 'edit_file', 'write_file', 'run_command', 'manage_task', 'search_web')

function Read-Text([string]$path) { return [IO.File]::ReadAllText($path, $utf8).Replace("`r`n", "`n") }

function Unquote-Yaml([string]$v) {
    $v = $v.Trim()
    if ($v.Length -ge 2 -and $v[0] -eq '"' -and $v[-1] -eq '"') {
        return $v.Substring(1, $v.Length - 2).Replace('\"', '"').Replace('\\', '\')
    }
    if ($v.Length -ge 2 -and $v[0] -eq "'" -and $v[-1] -eq "'") {
        return $v.Substring(1, $v.Length - 2).Replace("''", "'")
    }
    return $v
}

function Read-Frontmatter([string]$path) {
    $t = Read-Text $path
    $fm = @{}
    if (-not $t.StartsWith("---`n")) { return $fm }
    $end = $t.IndexOf("`n---`n", 4)
    if ($end -lt 0) { return $fm }
    $listKey = $null
    foreach ($line in $t.Substring(4, $end - 4).Split("`n")) {
        if ($line -match '^\s*-\s+(.*)$' -and $listKey) {
            $fm[$listKey] += @(Unquote-Yaml $Matches[1])
        } elseif ($line -match '^([A-Za-z][\w-]*):\s*(.*)$') {
            $k = $Matches[1]; $v = $Matches[2].Trim()
            if ($v -eq '') { $fm[$k] = @(); $listKey = $k }
            else { $fm[$k] = Unquote-Yaml $v; $listKey = $null }
        } elseif ($line.Trim()) {
            throw "$path has unparseable frontmatter line: $line"
        }
    }
    return $fm
}

function Strip-FencedCodeBlocks([string]$text) {
    $lines = $text.Split("`n")
    $out = New-Object System.Collections.Generic.List[string]
    $inFence = $false
    $fenceChar = ''
    $fenceLen = 0
    foreach ($line in $lines) {
        $trimmed = $line.TrimStart()
        if (-not $inFence) {
            if ($trimmed -match '^(`{3,}|~{3,})') {
                $inFence = $true
                $fenceChar = $Matches[1][0]
                $fenceLen = $Matches[1].Length
                continue
            }
            $out.Add($line)
        } else {
            if ($trimmed -match ("^" + [regex]::Escape([string]$fenceChar) + "{$fenceLen,}\s*$")) {
                $inFence = $false
            }
        }
    }
    return ($out -join "`n")
}

function Get-TreeSnapshot([string]$dir) {
    $map = @{}
    if (-not (Test-Path $dir)) { return $map }
    $full = (Resolve-Path $dir).Path.TrimEnd('\')
    foreach ($f in (Get-ChildItem $full -Recurse -File | Sort-Object FullName)) {
        $rel = $f.FullName.Substring($full.Length + 1)
        $map[$rel] = (Get-FileHash $f.FullName).Hash
    }
    return $map
}

# 1. Shared Antigravity Agents
$agents = @()
foreach ($f in (Get-ChildItem (Join-Path $repo 'agents') -Filter '*.md' | Sort-Object Name)) {
    try { $fm = Read-Frontmatter $f.FullName }
    catch { $problems.Add("agents/$($f.Name): $($_.Exception.Message)"); continue }
    if (-not $fm['name'] -or -not $fm['description']) { $problems.Add("agents/$($f.Name): needs name and description"); continue }
    if ($fm['name'] -cne $f.BaseName) { $problems.Add("agents/$($f.Name): name '$($fm['name'])' differs from the file name") }
    if ($fm['name'] -cnotmatch '^[a-z0-9_-]+$') { $problems.Add("agents/$($f.Name): name must be lowercase letters, digits, - or _") }
    if ($fm['subagent'] -ne 'true') { $problems.Add("agents/$($f.Name): subagent must be true") }
    if ($fm['mainAgent'] -ne 'false') { $problems.Add("agents/$($f.Name): mainAgent must be false") }
    if (-not $fm['tools'] -or $fm['tools'].Count -eq 0) {
        $problems.Add("agents/$($f.Name): tools list is missing or empty")
    } else {
        foreach ($tool in $fm['tools']) {
            if ($validAgyTools -notcontains $tool) { $problems.Add("agents/$($f.Name): unknown Antigravity tool '$tool'") }
        }
    }
    $agents += $fm['name']
}

# 2. Shared Skills
$skills = @()
foreach ($d in (Get-ChildItem (Join-Path $repo 'skills') -Directory | Where-Object { $_.Name -ne 'synced' } | Sort-Object Name)) {
    $file = Join-Path $d.FullName 'SKILL.md'
    if (-not (Test-Path $file)) { $problems.Add("skills/$($d.Name): no SKILL.md"); continue }
    try { $fm = Read-Frontmatter $file }
    catch { $problems.Add("skills/$($d.Name)/SKILL.md: $($_.Exception.Message)"); continue }
    if ($fm['name'] -cne $d.Name) { $problems.Add("skills/$($d.Name)/SKILL.md: name '$($fm['name'])' differs from the folder name") }
    if (-not $fm['description']) { $problems.Add("skills/$($d.Name)/SKILL.md: no description") }
    elseif ($fm['description'].Length -gt 1024) { $problems.Add("skills/$($d.Name)/SKILL.md: description exceeds 1024 chars") }
    elseif ($fm['description'] -notmatch 'Use only when') { $problems.Add("skills/$($d.Name)/SKILL.md: description should say 'Use only when ...'") }
    if ($d.Name -eq 'corn-mode' -and $fm['description']) {
        if ($fm['description'].Length -gt 400) {
            $problems.Add("skills/corn-mode/SKILL.md: description exceeds 400 chars ($($fm['description'].Length))")
        }
        foreach ($sm in [regex]::Matches($fm['description'], '(?<![A-Za-z0-9_.-])/(?:corn-stack:)?([a-z0-9-]+)(?![A-Za-z0-9_:-])')) {
            $citedSlug = $sm.Groups[1].Value
            if ($citedSlug -cne 'corn-mode') {
                $problems.Add("skills/corn-mode/SKILL.md: description must not enumerate '/$citedSlug' (keep entrypoint description concise)")
            }
        }
    }
    if ($fm['disable-model-invocation'] -ne 'true') { $problems.Add("skills/$($d.Name)/SKILL.md: disable-model-invocation must be true") }
    $skills += $d.Name
}

$principleSkills = @($skills | Where-Object { $_.StartsWith('principle-') })
$standaloneSkills = @($skills | Where-Object { $_ -ne 'corn-mode' -and (-not $_.StartsWith('principle-')) })
$playbooksDir = Join-Path $repo 'skills\corn-mode\playbooks'
$playbookFiles = if (Test-Path $playbooksDir) {
    @(Get-ChildItem $playbooksDir -File -Filter '*.md' | Sort-Object Name)
} else {
    @()
}

# 3. READMEs (agent/skill listings, total counts, and per-layer counts). CJK regex escapes keep this script ASCII-only.
$cjkCounter = '\' + 'u500B'; $fullComma = '\' + 'uFF0C'
$cjkStandalone = '\' + 'u7368\' + 'u7ACB'
$cjkReusablePrinciple = '\' + 'u53EF\' + 'u8907\' + 'u7528\' + 'u539F\' + 'u5247'
$fullLParen = '\' + 'uFF08'; $fullRParen = '\' + 'uFF09'
$readmes = @(
    @{
        file = 'README.md'
        agentRe = '(\d+) subagents'
        skillRe = '(\d+) skills in Agent Skills'
        layerChecks = @(
            @('(\d+) reusable principles', $principleSkills.Count, 'reusable principle'),
            @('(\d+) playbooks', $playbookFiles.Count, 'playbook'),
            @('(\d+) standalone skills', $standaloneSkills.Count, 'standalone skill'),
            @('### Skills \((\d+)\)', $standaloneSkills.Count, 'Skills section'),
            @('### Principles \((\d+)\)', $principleSkills.Count, 'Principles section')
        )
    },
    @{
        file = 'README.zh-TW.md'
        agentRe = "(\d+) $cjkCounter subagent"
        skillRe = "(\d+) $cjkCounter skill${fullComma}Agent Skills"
        layerChecks = @(
            @("(\d+) ${cjkCounter}${cjkReusablePrinciple}", $principleSkills.Count, 'reusable principle'),
            @("(\d+) $cjkCounter playbook", $playbookFiles.Count, 'playbook'),
            @("(\d+) ${cjkCounter}${cjkStandalone} skill", $standaloneSkills.Count, 'standalone skill'),
            @("### Skills${fullLParen}(\d+)${fullRParen}", $standaloneSkills.Count, 'Skills section'),
            @("### Principles${fullLParen}(\d+)${fullRParen}", $principleSkills.Count, 'Principles section')
        )
    }
)
foreach ($r in $readmes) {
    $path = Join-Path $repo $r.file
    if (-not (Test-Path $path)) { $problems.Add("$($r.file): missing"); continue }
    $t = Read-Text $path
    foreach ($a in $agents) { if (-not $t.Contains("``$a``")) { $problems.Add("$($r.file): agent $a is not listed") } }
    foreach ($s in $skills) { if (-not $t.Contains("``/$s``")) { $problems.Add("$($r.file): skill /$s is not listed") } }
    foreach ($pair in @(@($r.agentRe, $agents.Count, 'shared agent'), @($r.skillRe, $skills.Count, 'shared skill'))) {
        $m = [regex]::Match($t, $pair[0])
        if (-not $m.Success) { $problems.Add("$($r.file): no $($pair[2]) count found") }
        elseif ([int]$m.Groups[1].Value -ne $pair[1]) { $problems.Add("$($r.file): says $($m.Groups[1].Value) $($pair[2])s, the repo has $($pair[1])") }
    }
    foreach ($lc in $r.layerChecks) {
        $m = [regex]::Match($t, $lc[0])
        if (-not $m.Success) { $problems.Add("$($r.file): no $($lc[2]) count found") }
        elseif ([int]$m.Groups[1].Value -ne $lc[1]) { $problems.Add("$($r.file): says $($m.Groups[1].Value) $($lc[2])s, the repo has $($lc[1])") }
    }
}

# 4. targets\ is up to date with build.ps1 (non-mutating: builds into a temp dir and diffs)
if (-not $SkipTargetsDiff) {
    $targetsDir = Join-Path $repo 'targets'
    $tempOut = Join-Path ([IO.Path]::GetTempPath()) ("corn_stack_check_" + [Guid]::NewGuid().ToString('N'))
    try {
        $before = Get-TreeSnapshot $targetsDir
        & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $repo 'build.ps1') -OutDir $tempOut | Out-Null
        if ($LASTEXITCODE -ne 0) {
            $problems.Add("build.ps1 failed (exit code $LASTEXITCODE)")
        } else {
            $after = Get-TreeSnapshot $tempOut
            $diffFiles = @()
            foreach ($k in $after.Keys) {
                if (-not $before.ContainsKey($k) -or $before[$k] -ne $after[$k]) { $diffFiles += $k }
            }
            foreach ($k in $before.Keys) {
                if (-not $after.ContainsKey($k)) { $diffFiles += $k }
            }
            if ($diffFiles.Count -gt 0) {
                $sample = ($diffFiles | Sort-Object | Select-Object -First 5) -join ', '
                $problems.Add("targets\ is out of date ($($diffFiles.Count) files differ, e.g. $sample). Run .\build.ps1 and re-run check.ps1.")
            }
        }
    } finally {
        if (Test-Path $tempOut) { Remove-Item -Recurse -Force $tempOut -ErrorAction SilentlyContinue }
    }
}

# 5. ASCII-only PowerShell scripts (recursive, excluding .git, targets, and local-backups)
foreach ($f in (Get-ChildItem $repo -Recurse -File -Filter '*.ps1' | Where-Object { $_.FullName -notmatch '\\(?:\.git|targets|local-backups)\\' })) {
    $bytes = [IO.File]::ReadAllBytes($f.FullName)
    $bad = @($bytes | Where-Object { $_ -gt 127 }).Count
    if ($bad -gt 0) {
        $relPs = $f.FullName.Substring($repo.Length + 1).Replace('\', '/')
        $problems.Add("${relPs}: $bad non-ASCII bytes")
    }
}

# 6. Plugin manifests (Antigravity plugin.json and Claude Code marketplace.json), version & per-layer count parity
$manifestLayerChecks = @(
    @('(\d+) role-based subagents', $agents.Count, 'role-based subagent'),
    @('(\d+) reusable principles', $principleSkills.Count, 'reusable principle'),
    @('(\d+) playbooks', $playbookFiles.Count, 'playbook'),
    @('(\d+) standalone skills', $standaloneSkills.Count, 'standalone skill')
)
$pluginFile = Join-Path $repo 'plugin.json'
$pluginVersion = $null
if (-not (Test-Path $pluginFile)) {
    $problems.Add('plugin.json: missing')
} else {
    try {
        $pj = (Read-Text $pluginFile) | ConvertFrom-Json
        if (-not $pj.name -or ($pj.name -cnotmatch '^[a-z0-9_-]+$')) {
            $problems.Add('plugin.json: name must be lowercase letters, digits, - or _')
        }
        if (-not $pj.version -or ($pj.version -cnotmatch '^\d+\.\d+\.\d+$')) {
            $problems.Add('plugin.json: version must be semver (MAJOR.MINOR.PATCH)')
        } else {
            $pluginVersion = $pj.version
        }
        $pDesc = if ($pj.description) { [string]$pj.description } else { '' }
        if ($pDesc.Length -gt 400) {
            $problems.Add("plugin.json: description exceeds 400 chars ($($pDesc.Length))")
        }
        foreach ($mlc in $manifestLayerChecks) {
            $m = [regex]::Match($pDesc, $mlc[0])
            if (-not $m.Success) { $problems.Add("plugin.json: description missing $($mlc[2]) count") }
            elseif ([int]$m.Groups[1].Value -ne $mlc[1]) { $problems.Add("plugin.json: description says $($m.Groups[1].Value) $($mlc[2])s, the repo has $($mlc[1])") }
        }
    } catch {
        $problems.Add("plugin.json: invalid JSON ($($_.Exception.Message))")
    }
}
$marketFile = Join-Path $repo '.claude-plugin\marketplace.json'
if (-not (Test-Path $marketFile)) {
    $problems.Add('.claude-plugin/marketplace.json: missing')
} else {
    try {
        $mj = (Read-Text $marketFile) | ConvertFrom-Json
        if (-not $mj.name -or -not $mj.plugins -or $mj.plugins.Count -eq 0) {
            $problems.Add('.claude-plugin/marketplace.json: needs name and at least one plugin entry')
        } else {
            foreach ($pe in $mj.plugins) {
                if ($pluginVersion -and ($pe.version -cne $pluginVersion)) {
                    $problems.Add(".claude-plugin/marketplace.json: plugin '$($pe.name)' version '$($pe.version)' differs from plugin.json '$pluginVersion'")
                }
                $mDesc = if ($pe.description) { [string]$pe.description } else { '' }
                if ($mDesc.Length -gt 400) {
                    $problems.Add(".claude-plugin/marketplace.json: plugin '$($pe.name)' description exceeds 400 chars ($($mDesc.Length))")
                }
                foreach ($mlc in $manifestLayerChecks) {
                    $m = [regex]::Match($mDesc, $mlc[0])
                    if (-not $m.Success) { $problems.Add(".claude-plugin/marketplace.json: plugin '$($pe.name)' description missing $($mlc[2]) count") }
                    elseif ([int]$m.Groups[1].Value -ne $mlc[1]) { $problems.Add(".claude-plugin/marketplace.json: plugin '$($pe.name)' description says $($m.Groups[1].Value) $($mlc[2])s, the repo has $($mlc[1])") }
                }
                if ((-not $SkipTargetsDiff) -and $pe.source -is [string] -and $pe.source.StartsWith('./')) {
                    $srcPath = Join-Path $repo ($pe.source.Substring(2).Replace('/', '\'))
                    if (-not (Test-Path -LiteralPath $srcPath)) {
                        $problems.Add(".claude-plugin/marketplace.json: plugin source '$($pe.source)' does not exist")
                    }
                }
            }
        }
    } catch {
        $problems.Add(".claude-plugin/marketplace.json: invalid JSON ($($_.Exception.Message))")
    }
}
if ($pluginVersion) {
    $claudeSkillsDir = Join-Path $repo 'targets\claude\skills'
    if ((-not $SkipTargetsDiff) -or (Test-Path $claudeSkillsDir)) {
        foreach ($s in $skills) {
            if (-not $s.StartsWith('principle-')) {
                $claudeSkillFile = Join-Path $repo "targets\claude\skills\$s\SKILL.md"
                if (-not (Test-Path $claudeSkillFile)) {
                    $problems.Add("targets/claude/skills/$s/SKILL.md: missing")
                } else {
                    try {
                        $cfm = Read-Frontmatter $claudeSkillFile
                        if (-not $cfm['argument-hint']) {
                            $problems.Add("targets/claude/skills/$s/SKILL.md: missing 'argument-hint' (add '$s' to claudeSkillHints in build.ps1)")
                        }
                    } catch {
                        $problems.Add("targets/claude/skills/$s/SKILL.md: $($_.Exception.Message)")
                    }
                }
            }
        }
    }
    if (-not $SkipTargetsDiff) {
        $claudePluginFile = Join-Path $repo 'targets\claude\.claude-plugin\plugin.json'
        if (-not (Test-Path $claudePluginFile)) {
            $problems.Add('targets/claude/.claude-plugin/plugin.json: missing')
        } else {
            try {
                $cpj = (Read-Text $claudePluginFile) | ConvertFrom-Json
                if ($cpj.version -cne $pluginVersion) {
                    $problems.Add("targets/claude/.claude-plugin/plugin.json: version '$($cpj.version)' differs from plugin.json '$pluginVersion'")
                }
            } catch {
                $problems.Add("targets/claude/.claude-plugin/plugin.json: invalid JSON ($($_.Exception.Message))")
            }
        }
        foreach ($s in $skills) {
            $yamlPath = Join-Path $repo "targets\codex\skills\$s\agents\openai.yaml"
            if (-not (Test-Path $yamlPath)) {
                $problems.Add("targets/codex/skills/$s/agents/openai.yaml: missing")
            } elseif ((Read-Text $yamlPath) -notmatch 'allow_implicit_invocation:\s*false') {
                $problems.Add("targets/codex/skills/$s/agents/openai.yaml: missing 'allow_implicit_invocation: false'")
            }
        }
    }
    foreach ($rm in @('README.md', 'README.zh-TW.md')) {
        $rp = Join-Path $repo $rm
        if (Test-Path $rp) {
            if (-not (Read-Text $rp).Contains("``v$pluginVersion``")) {
                $problems.Add("${rm}: missing matching version badge ``v$pluginVersion``")
            }
        }
    }
}

# 7. Internal relative links and skill path pointers (ignoring fenced code blocks)
$mdChecks = @(Get-ChildItem (Join-Path $repo 'skills') -Recurse -File -Filter '*.md' | Where-Object { $_.FullName -notmatch '\\synced\\' })
$mdChecks += @(Get-ChildItem (Join-Path $repo 'agents') -File -Filter '*.md')
$docsDir = Join-Path $repo 'docs'
if (Test-Path $docsDir) {
    $mdChecks += @(Get-ChildItem $docsDir -Recurse -File -Filter '*.md')
}
$evalsDir = Join-Path $repo 'evals'
if (Test-Path $evalsDir) {
    $mdChecks += @(Get-ChildItem $evalsDir -Recurse -File -Filter '*.md')
}
foreach ($rm in @('README.md', 'README.zh-TW.md')) {
    $p = Join-Path $repo $rm
    if (Test-Path $p) { $mdChecks += Get-Item $p }
}
foreach ($mf in $mdChecks) {
    $txt = Strip-FencedCodeBlocks (Read-Text $mf.FullName)
    $relFile = $mf.FullName.Substring($repo.Length + 1).Replace('\', '/')
    foreach ($m in [regex]::Matches($txt, '\[[^\]]+\]\(([^)]+)\)')) {
        $href = $m.Groups[1].Value.Trim()
        if ($href -match '^(https?://|#|mailto:)' -or $href.Contains('<')) { continue }
        $clean = ($href -split '#')[0]
        if (-not $clean) { continue }
        $target = Join-Path $mf.DirectoryName ($clean.Replace('/', '\'))
        if (-not (Test-Path -LiteralPath $target)) {
            $problems.Add("${relFile}: broken relative link '$href'")
        }
    }
    if ($relFile.StartsWith('skills/')) {
        $skillName = $relFile.Split('/')[1]
        $skillRoot = Join-Path (Join-Path $repo 'skills') $skillName
        foreach ($m in [regex]::Matches($txt, '`((?:\.\./|playbooks/|references/|scripts/)[^`]+\.(?:md|py|ps1|json|yaml|yml|txt|sh))`')) {
            $ptr = $m.Groups[1].Value.Trim()
            if ($ptr.Contains('<') -or $ptr.Contains('*')) { continue }
            $winPtr = $ptr.Replace('/', '\')
            $targetLocal = Join-Path $mf.DirectoryName $winPtr
            $targetSkill = Join-Path $skillRoot $winPtr
            $ok = (Test-Path -LiteralPath $targetLocal) -or ((-not $ptr.StartsWith('..')) -and (Test-Path -LiteralPath $targetSkill))
            if (-not $ok) {
                $problems.Add("${relFile}: broken path pointer '$ptr'")
            }
        }
    }
}

# 8. Layered Skill Architecture Boundaries (Fitness Function)
foreach ($d in (Get-ChildItem (Join-Path $repo 'skills') -Directory | Where-Object { $_.Name -ne 'synced' } | Sort-Object Name)) {
    $sName = $d.Name
    if ($sName -eq 'corn-mode') { continue }
    $subdirs = Get-ChildItem $d.FullName -Directory
    if ($sName.StartsWith('principle-')) {
        foreach ($sub in $subdirs) {
            $problems.Add("skills/${sName}: principle skill must not have subdirectories (found '$($sub.Name)')")
        }
    } else {
        foreach ($sub in $subdirs) {
            if (@('references', 'scripts') -notcontains $sub.Name) {
                $problems.Add("skills/${sName}: forbidden subdirectory '$($sub.Name)' (only 'references' and 'scripts' are allowed)")
            }
        }
    }
}

foreach ($mf in $mdChecks) {
    $relFile = $mf.FullName.Substring($repo.Length + 1).Replace('\', '/')
    if (-not $relFile.StartsWith('skills/')) { continue }
    $skillName = $relFile.Split('/')[1]

    $txt = Read-Text $mf.FullName
    $fmText = ''
    $bodyText = $txt
    if ($txt.StartsWith("---`n")) {
        $fmEnd = $txt.IndexOf("`n---`n", 4)
        if ($fmEnd -ge 0) {
            $fmText = $txt.Substring(4, $fmEnd - 4)
            $bodyText = $txt.Substring($fmEnd + 5)
        }
    }
    $scanText = $fmText + "`n" + (Strip-FencedCodeBlocks $bodyText)

    if ($skillName -eq 'corn-mode') {
        if ($relFile.StartsWith('skills/corn-mode/playbooks/')) {
            if ($scanText -match '\.\./SKILL\.md') {
                $problems.Add("${relFile}: playbook must not reference '../SKILL.md' (no Playbook -> Mode dependency)")
            }
            if ($scanText -match '(?<![A-Za-z0-9_.-])/(?:corn-stack:)?corn-mode(?![A-Za-z0-9_.-])') {
                $problems.Add("${relFile}: playbook must not reference '/corn-mode' or '/corn-stack:corn-mode' (no Playbook -> Mode dependency)")
            }
        }
        continue
    }

    if ($skillName.StartsWith('principle-')) {
        if ($scanText -match '\.\./') {
            $problems.Add("${relFile}: principle skill must not reference parent paths ('../')")
        }
        foreach ($other in $skills) {
            if ($other -eq $skillName) { continue }
            $esc = [regex]::Escape($other)
            if ($scanText -match "(?<![A-Za-z0-9_.-])/(?:corn-stack:)?$esc(?![A-Za-z0-9_.-])") {
                $problems.Add("${relFile}: principle skill must not reference '/$other'")
            }
        }
    } else {
        if ($scanText -match '(?<![A-Za-z0-9_.-])(?:\.\./)?corn-mode/') {
            $problems.Add("${relFile}: skill must not reference 'corn-mode/' (no Skill -> Mode dependency)")
        }
        if ($scanText -match '(?<![A-Za-z0-9_.-])playbooks/') {
            $problems.Add("${relFile}: skill must not reference 'playbooks/' (no Skill -> Playbook dependency)")
        }
        if ($scanText -match '(?<![A-Za-z0-9_.-])/(?:corn-stack:)?corn-mode(?![A-Za-z0-9_.-])') {
            $problems.Add("${relFile}: skill must not reference '/corn-mode' or '/corn-stack:corn-mode' (no Skill -> Mode dependency)")
        }
        foreach ($other in $skills) {
            if ($other -eq $skillName -or $other -eq 'corn-mode' -or $other.StartsWith('principle-')) { continue }
            $esc = [regex]::Escape($other)
            if ($scanText -match "(?<![A-Za-z0-9_.-])\.\./$esc/") {
                $problems.Add("${relFile}: skill must not reference sibling skill '../$other/'")
            }
            if ($scanText -match "(?<![A-Za-z0-9_.-])/(?:corn-stack:)?$esc(?![A-Za-z0-9_.-])") {
                $problems.Add("${relFile}: skill must not reference sibling skill '/$other'")
            }
        }
    }
}

$cornModeSkillPath = Join-Path $repo 'skills\corn-mode\SKILL.md'
if (Test-Path $cornModeSkillPath) {
    $cmBody = Strip-FencedCodeBlocks (Read-Text $cornModeSkillPath)
    foreach ($s in $skills) {
        if ($s -eq 'corn-mode') { continue }
        if (-not $cmBody.Contains("../$s/SKILL.md")) {
            $problems.Add("skills/corn-mode/SKILL.md: missing route/index pointer '../$s/SKILL.md'")
        }
    }
    foreach ($pb in $playbookFiles) {
        if (-not $cmBody.Contains("playbooks/$($pb.Name)")) {
            $problems.Add("skills/corn-mode/SKILL.md: missing route pointer 'playbooks/$($pb.Name)'")
        }
    }

    # Section-scoped Principles Index parity: every skills/principle-*/SKILL.md must appear under '## Principles Index'
    # with an exact Title Case match against the leaf SKILL.md H1 heading, and no stale/ghost rows.
    $cmLines = $cmBody.Split("`n")
    $inPrinciplesIndex = $false
    $foundPrinciplesIndex = $false
    $indexedPrinciples = @{}
    foreach ($line in $cmLines) {
        if (-not $inPrinciplesIndex) {
            if ($line -match '^##\s+Principles Index\s*$') {
                $inPrinciplesIndex = $true
                $foundPrinciplesIndex = $true
            }
            continue
        }
        if ($line -match '^##\s+') { break }
        if ($line -match '^\|\s*\*\*([^*]+)\*\*\s*\|\s*`?\.\./(principle-[a-z0-9-]+)/SKILL\.md`?\s*\|') {
            $rowTitle = $Matches[1].Trim()
            $rowSlug = $Matches[2].Trim()
            if ($indexedPrinciples.ContainsKey($rowSlug)) {
                $problems.Add("skills/corn-mode/SKILL.md: '## Principles Index' has duplicate entry for '$rowSlug'")
            } else {
                $indexedPrinciples[$rowSlug] = $rowTitle
            }
            if ($principleSkills -notcontains $rowSlug) {
                $problems.Add("skills/corn-mode/SKILL.md: '## Principles Index' references unknown principle '$rowSlug'")
            }
        }
    }
    if (-not $foundPrinciplesIndex) {
        $problems.Add("skills/corn-mode/SKILL.md: missing '## Principles Index' section")
    } else {
        foreach ($p in $principleSkills) {
            $pFile = Join-Path $repo "skills\$p\SKILL.md"
            $pText = Read-Text $pFile
            $pBody = $pText
            if ($pText.StartsWith("---`n")) {
                $pEnd = $pText.IndexOf("`n---`n", 4)
                if ($pEnd -ge 0) { $pBody = $pText.Substring($pEnd + 5) }
            }
            $h1Match = [regex]::Match($pBody, '(?m)^#\s+(.+?)\s*$')
            if (-not $h1Match.Success) {
                $problems.Add("skills/$p/SKILL.md: missing H1 title heading")
                continue
            }
            $leafTitle = $h1Match.Groups[1].Value.Trim()
            if (-not $indexedPrinciples.ContainsKey($p)) {
                $problems.Add("skills/corn-mode/SKILL.md: '## Principles Index' missing entry for '../$p/SKILL.md'")
            } elseif ($indexedPrinciples[$p] -cne $leafTitle) {
                $problems.Add("skills/corn-mode/SKILL.md: '## Principles Index' title '$($indexedPrinciples[$p])' for '$p' does not match leaf title '$leafTitle'")
            }
        }
    }
}

# 9. Closed-loop Python verification (compile scripts, run tests\, self-audit tests\)
$pyCmd = $null
$pyPrefix = @()
if (Get-Command uv -ErrorAction SilentlyContinue) {
    $pyCmd = 'uv'
    $pyPrefix = @('run', '--no-project', 'python', '-I')
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $pyCmd = 'python'
    $pyPrefix = @('-I')
}
$pyScripts = @(Get-ChildItem (Join-Path $repo 'skills') -Recurse -File -Filter '*.py' | Where-Object { $_.FullName -notmatch '\\__pycache__\\' })
$testsDir = Join-Path $repo 'tests'
if (-not $pyCmd) {
    $problems.Add("python runtime not found (need uv or python to verify scripts and tests/)")
} else {
    $prevEap = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        foreach ($ps in $pyScripts) {
            $relPy = $ps.FullName.Substring($repo.Length + 1).Replace('\', '/')
            $compileOut = & $pyCmd @pyPrefix -c "import ast, pathlib, sys; p = pathlib.Path(sys.argv[1]); ast.parse(p.read_text(encoding='utf-8'), filename=str(p))" $ps.FullName 2>&1 | ForEach-Object { "$_" }
            if ($LASTEXITCODE -ne 0) {
                $problems.Add("${relPy}: syntax check failed ($($compileOut -join ' '))")
            }
        }
        if (Test-Path $testsDir) {
            $prevLocation = Get-Location
            try {
                Set-Location $repo
                $utOut = & $pyCmd @pyPrefix -m unittest discover -s $testsDir -p 'test_*.py' 2>&1 | ForEach-Object { "$_" }
                if ($LASTEXITCODE -ne 0) {
                    $tail = ($utOut | Select-Object -Last 8) -join ' | '
                    $problems.Add("tests/: unittest failed (exit $LASTEXITCODE): $tail")
                }
            } finally {
                Set-Location $prevLocation
            }
            $auditor = Join-Path $repo 'skills\test-slop-audit\scripts\audit_test_slop.py'
            if (Test-Path $auditor) {
                $slopOut = & $pyCmd @pyPrefix $auditor $testsDir --strict 2>&1 | ForEach-Object { "$_" }
                if ($LASTEXITCODE -ne 0) {
                    $tail = ($slopOut | Select-Object -Last 8) -join ' | '
                    $problems.Add("tests/: audit_test_slop.py --strict failed (exit $LASTEXITCODE): $tail")
                }
            }
        }
    } finally {
        $ErrorActionPreference = $prevEap
    }
}

# 10. Diagram parity, roadmap coverage, and evals/ ratchet
$archMdPath = Join-Path $repo 'docs\diagrams\skills-arch.md'
if (Test-Path $archMdPath) {
    $archMdText = Read-Text $archMdPath
    $cjkSkillUnit = '\' + 'u500B\' + 'u6280\' + 'u80FD'
    $archChecks = @(
        @("(\d+)\s+$cjkSkillUnit", $skills.Count, 'total skill'),
        @('(\d+)\s+Skills', $standaloneSkills.Count, 'standalone skill'),
        @('(\d+)\s+Principles', $principleSkills.Count, 'principle'),
        @('(\d+)\s+Playbooks', $playbookFiles.Count, 'playbook'),
        @('(\d+)\s+Subagents', $agents.Count, 'subagent')
    )
    foreach ($ac in $archChecks) {
        $m = [regex]::Match($archMdText, $ac[0])
        if (-not $m.Success) { $problems.Add("docs/diagrams/skills-arch.md: missing $($ac[2]) count") }
        elseif ([int]$m.Groups[1].Value -ne $ac[1]) {
            $problems.Add("docs/diagrams/skills-arch.md: says $($m.Groups[1].Value) $($ac[2])s, the repo has $($ac[1])")
        }
    }
    foreach ($s in $standaloneSkills) {
        if (-not $archMdText.Contains("skills/$s/SKILL.md")) {
            $problems.Add("docs/diagrams/skills-arch.md: missing grounding evidence for standalone skill 'skills/$s/SKILL.md'")
        }
    }
}

$archHtmlPath = Join-Path $repo 'docs\diagrams\skills-arch.html'
if ((Test-Path $archHtmlPath) -and $pyCmd) {
    $rendererPath = Join-Path $repo 'skills\create-diagram\scripts\render_diagram.py'
    if (-not (Test-Path $rendererPath)) {
        $rendererPath = Join-Path $PSScriptRoot 'skills\create-diagram\scripts\render_diagram.py'
    }
    if (Test-Path $rendererPath) {
        $prevEapDiag = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        try {
            $verOut = & $pyCmd @pyPrefix $rendererPath --verify-html $archHtmlPath --repo-root $repo 2>&1 | ForEach-Object { "$_" }
            if ($LASTEXITCODE -ne 0) {
                $tail = ($verOut | Select-Object -Last 8) -join ' | '
                $problems.Add("docs/diagrams/skills-arch.html: render_diagram.py --verify-html failed (exit $LASTEXITCODE): $tail")
            }
        } finally {
            $ErrorActionPreference = $prevEapDiag
        }
    }
}

$roadmapPath = Join-Path $repo 'docs\roadmap.md'
if (Test-Path $roadmapPath) {
    $roadmapText = Read-Text $roadmapPath
    foreach ($s in $standaloneSkills) {
        if (-not $roadmapText.Contains("``/$s``")) {
            $problems.Add("docs/roadmap.md: missing standalone skill '/$s'")
        }
    }
}

if (Test-Path $evalsDir) {
    $evalsLegacyAllowlist = @(
        'adversarial-qa',
        'create-diagram',
        'first-principle',
        'forge',
        'principle-diagnose-before-refactoring',
        'principle-fresh-independent-review',
        'principle-ground-in-source-truth',
        'principle-test-behavior-not-mocks',
        'setup-corn-stack',
        'test-slop-audit'
    )
    foreach ($s in $skills) {
        if ($s -eq 'corn-mode') {
            $hasModeEval = (Test-Path (Join-Path $evalsDir 'corn-mode-orchestration.md')) -or (Test-Path (Join-Path $evalsDir 'corn-mode.md'))
            if (-not $hasModeEval) {
                $problems.Add("evals/: missing eval scenario for 'corn-mode' ('evals/corn-mode-orchestration.md')")
            }
            continue
        }
        $evalPath = Join-Path $evalsDir "$s.md"
        $hasEval = Test-Path $evalPath
        $isLegacy = $evalsLegacyAllowlist -contains $s
        if ((-not $hasEval) -and (-not $isLegacy)) {
            $problems.Add("evals/: missing eval scenario 'evals/$s.md' (new skills must ship with paired evals)")
        } elseif ($hasEval -and $isLegacy) {
            $problems.Add("evals/: '$s' now has evals/$s.md -- remove '$s' from evalsLegacyAllowlist in check.ps1 to tighten the ratchet")
        }
    }
}

# 11. VCS ignore hygiene: catch unanchored .gitignore rules silently hiding source files
if ((Get-Command git -ErrorAction SilentlyContinue) -and (Test-Path (Join-Path $repo '.git'))) {
    $prevEapGit = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $ignoredLines = & git -C $repo status --ignored=matching -s -- agents skills tests docs evals 2>&1 | ForEach-Object { "$_" }
        if ($LASTEXITCODE -eq 0) {
            foreach ($line in $ignoredLines) {
                if ($line -match '^!!\s+(.+)$') {
                    $ignPath = $Matches[1].Trim().Trim('"').Replace('\', '/')
                    if ($ignPath -eq 'skills/synced/' -or $ignPath -match '(^|/)__pycache__/?$') { continue }
                    $problems.Add("vcs-ignore: tracked source root has silently ignored path '$ignPath'")
                }
            }
        }
    } finally {
        $ErrorActionPreference = $prevEapGit
    }
}

Write-Host "Checked $($agents.Count) shared agents, $($skills.Count) shared skills, $($pyScripts.Count) Python scripts."
if ($problems.Count -eq 0) { Write-Host 'PASS'; exit 0 }
$problems | ForEach-Object { Write-Host "  $_" }
Write-Host "FAIL ($($problems.Count) problems)"
exit 1
