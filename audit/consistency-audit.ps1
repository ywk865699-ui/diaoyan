#!/usr/bin/env pwsh
<#
.SYNOPSIS
    v1.0 文档一致性静态检查脚本。

.DESCRIPTION
    只做「文本与元数据的静态检查」，用于复核 10-V1.0一致性审计报告.md 中可机器化的那部分结论。
    本脚本：
      - 不执行任何被调研项目的代码；
      - 不联网；
      - 不做运行验证；
      - 不涉及 P8 盲测、隐藏问题清单或任何评分。

    因此脚本输出只能支持「文档一致性」结论，不能支持「体系有效性」结论。

.PARAMETER RepoRoot
    仓库根目录。默认取本脚本所在目录的上一级。

.PARAMETER OutputPath
    可选。把完整输出同时写入该文件（UTF-8）。

.EXAMPLE
    pwsh -File audit/consistency-audit.ps1
    pwsh -File audit/consistency-audit.ps1 -OutputPath audit/output/audit-run.txt
#>
[CmdletBinding()]
param(
    [string]$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path,
    [string]$OutputPath
)

$ErrorActionPreference = 'Stop'

# ---------- 口径常量 ----------
$Authority  = '04-通用评价指标与评分体系.md'          # 唯一权威源，不参与「外泄」类检查
$SelfReport = '10-V1.0一致性审计报告.md'             # 本报告自身含检索关键词，计入会自指失真
$AllFiles = @(
    '00-交付物索引.md'
    '01-调研体系设计与方法论.md'
    '02-候选调研工具与能力比较.md'
    '03-通用科研开源项目专业调研工作流.md'
    '04-通用评价指标与评分体系.md'
    '05-调研工具及使用方式.md'
    '06-可直接复用的调研提示词.md'
    '07-给GPT的交接说明.md'
    '08-工作流测试样本清单.md'
    '09-V1.0修订记录.md'
    '10-V1.0一致性审计报告.md'
    '11-P8工作流质量验证方案.md'
)
# 「外泄/重复定义」类检查的扫描范围：排除 04（权威源）与 10（报告自身）
$ScanScope = $AllFiles | Where-Object { $_ -ne $Authority -and $_ -ne $SelfReport }

$script:Issues = 0
function Write-Section([string]$Title) {
    Write-Output ''
    Write-Output ('=' * 78)
    Write-Output $Title
    Write-Output ('=' * 78)
}
function Write-Result([string]$Level, [string]$Message) {
    if ($Level -eq 'FAIL') { $script:Issues++ }
    Write-Output ("[{0,-4}] {1}" -f $Level, $Message)
}
function Read-Doc([string]$Name) {
    $p = Join-Path $RepoRoot $Name
    if (-not (Test-Path -LiteralPath $p)) { throw "缺少文件: $Name" }
    return Get-Content -LiteralPath $p -Encoding UTF8
}

# ---------- 环境信息 ----------
Write-Section '运行环境'
Write-Output ("仓库根目录 : {0}" -f $RepoRoot)
Write-Output ("PowerShell : {0}" -f $PSVersionTable.PSVersion.ToString())
$headSha = try { (& git -C $RepoRoot rev-parse HEAD 2>$null) } catch { 'unknown' }
Write-Output ("git HEAD   : {0}" -f $headSha)
$dirty = try { (& git -C $RepoRoot status --porcelain 2>$null) } catch { '' }
Write-Output ("工作区状态 : {0}" -f $(if ([string]::IsNullOrWhiteSpace($dirty)) { 'clean' } else { 'dirty（结果对应工作区，不对应任何已提交版本）' }))
Write-Output ''
Write-Output '说明：本脚本为静态文本检查，不构成运行验证。'

# ---------- 检查 1：04 引用悬空 ----------
Write-Section '检查 1 / 04 章节引用是否存在悬空'
$authLines = Read-Doc $Authority
$headings = @{}
foreach ($ln in $authLines) {
    if ($ln -match '^#{2,4}\s+(\d+(?:\.\d+)*)') { $headings[$Matches[1]] = $true }
}
Write-Output ("04 实际标题编号数: {0}" -f $headings.Count)

$totalRefs = 0
$danglingRefs = @()
foreach ($f in $ScanScope) {
    $lines = Read-Doc $f
    $fileRefs = 0
    for ($i = 0; $i -lt $lines.Count; $i++) {
        foreach ($m in [regex]::Matches($lines[$i], '`04`\s*§(\d+(?:\.\d+)*)')) {
            $fileRefs++
            $totalRefs++
            $sec = $m.Groups[1].Value
            if (-not $headings.ContainsKey($sec)) {
                $danglingRefs += ("{0}:L{1} → §{2}" -f $f, ($i + 1), $sec)
            }
        }
    }
    Write-Output ("  {0,-34} 引用 {1,3} 条" -f $f, $fileRefs)
}
Write-Output ("合计引用 token: {0}" -f $totalRefs)
if ($danglingRefs.Count -eq 0) {
    Write-Result 'PASS' '悬空引用 0 条'
} else {
    Write-Result 'FAIL' ("悬空引用 {0} 条：" -f $danglingRefs.Count)
    $danglingRefs | ForEach-Object { Write-Output ("         {0}" -f $_) }
}

# ---------- 检查 2：α 是否外泄数值 ----------
Write-Section '检查 2 / α 是否存在 04 之外的数值定义'
$alphaLines = @()
foreach ($f in $ScanScope) {
    $lines = Read-Doc $f
    for ($i = 0; $i -lt $lines.Count; $i++) {
        if ($lines[$i] -match 'α') {
            # 判定「α 后紧跟数值」前，先剥离章节号（如 §5.2、§4.9），否则 "α 数值见 `04` §5.2" 会被误判为 α=5.2
            $probe = $lines[$i] -replace '`04`\s*§\d+(?:\.\d+)*', '' -replace '§\d+(?:\.\d+)*', ''
            $hasNumber = $probe -match 'α[^。；\n]{0,12}?\d+\.\d+'
            $alphaLines += [pscustomobject]@{ File = $f; Line = $i + 1; HasNumber = $hasNumber; Text = $lines[$i].Trim() }
        }
    }
}
Write-Output ("含 α 的行: {0}" -f $alphaLines.Count)
foreach ($a in $alphaLines) { Write-Output ("  {0}:L{1} 数值?={2}  {3}" -f $a.File, $a.Line, $a.HasNumber, $a.Text) }
$alphaNum = @($alphaLines | Where-Object { $_.HasNumber })
if ($alphaNum.Count -eq 0) {
    Write-Result 'PASS' 'α 数值定义 0 处'
} else {
    Write-Result 'FAIL' ("发现 {0} 处 α 后紧跟数值，需人工判定是否为第二套定义" -f $alphaNum.Count)
}

# ---------- 检查 3：四量公式是否外泄定义 ----------
Write-Section '检查 3 / 四量公式是否存在 04 之外的定义'
$formulaHits = @()
foreach ($f in $ScanScope) {
    $lines = Read-Doc $f
    for ($i = 0; $i -lt $lines.Count; $i++) {
        if ($lines[$i] -match 'S_known\s*=|S_min\s*=|S_max\s*=|S_min\s*≤') {
            $formulaHits += ("{0}:L{1}  {2}" -f $f, ($i + 1), $lines[$i].Trim())
        }
    }
}
Write-Output ("命中行: {0}" -f $formulaHits.Count)
$formulaHits | ForEach-Object { Write-Output ("  {0}" -f $_) }
Write-Result 'INFO' '以上命中行需人工判读「定义 / 填空模板 / 标注速查」三种性质，脚本不自动判定'

# ---------- 检查 4：覆盖率阈值关键值是否外泄 ----------
Write-Section '检查 4 / 覆盖率阈值关键值（0.80 / 0.50）是否出现在 04 之外'
$thrHits = @()
foreach ($f in $ScanScope) {
    $lines = Read-Doc $f
    for ($i = 0; $i -lt $lines.Count; $i++) {
        if ($lines[$i] -match '0\.80|0\.50') {
            $thrHits += ("{0}:L{1}  {2}" -f $f, ($i + 1), $lines[$i].Trim())
        }
    }
}
Write-Output ("命中行: {0}" -f $thrHits.Count)
$thrHits | ForEach-Object { Write-Output ("  {0}" -f $_) }
if ($thrHits.Count -eq 0) { Write-Result 'PASS' '阈值关键值 0 处外泄' } else { Write-Result 'WARN' '需人工判定是否构成阈值区间定义' }

# ---------- 检查 5：硬门槛条件是否外泄 ----------
Write-Section '检查 5 / 硬门槛 HG-01..04 的出现位置'
$hgHits = @()
foreach ($f in $ScanScope) {
    $lines = Read-Doc $f
    for ($i = 0; $i -lt $lines.Count; $i++) {
        if ($lines[$i] -match 'HG-0[1-4]') {
            $hgHits += ("{0}:L{1}  {2}" -f $f, ($i + 1), $lines[$i].Trim())
        }
    }
}
Write-Output ("命中行: {0}" -f $hgHits.Count)
$hgHits | ForEach-Object { Write-Output ("  {0}" -f $_) }
Write-Result 'INFO' '需人工确认每一处是「引用」而非「重述判定条件」'

# ---------- 检查 6：指标编号唯一性 ----------
Write-Section '检查 6 / 指标编号唯一性与数量'
$g = @([regex]::Matches(($authLines -join "`n"), 'G\d{2}') | ForEach-Object { $_.Value } | Sort-Object -Unique)
$t = @([regex]::Matches(($authLines -join "`n"), 'T\d-\d{2}') | ForEach-Object { $_.Value } | Sort-Object -Unique)
$s = @([regex]::Matches(($authLines -join "`n"), 'S\d{2}') | ForEach-Object { $_.Value } | Sort-Object -Unique)
Write-Output ("G 唯一编号 {0} 个: {1}" -f $g.Count, ($g -join ' '))
Write-Output ("T 唯一编号 {0} 个" -f $t.Count)
Write-Output ("S 唯一编号 {0} 个: {1}" -f $s.Count, ($s -join ' '))
Write-Output ("合计唯一编号: {0}" -f ($g.Count + $t.Count + $s.Count))

# 重复检测：同一编号在同一小节内被定义两次（取「行首列表项 + 编号」粗判）
$dup = @()
$allTokens = @()
foreach ($ln in $authLines) {
    foreach ($m in [regex]::Matches($ln, '(?:^|\|\s*)(G\d{2}|T\d-\d{2}|S\d{2})(?=\s*[|｜:：])')) {
        $allTokens += $m.Groups[1].Value
    }
}
$dups = $allTokens | Group-Object | Where-Object { $_.Count -gt 1 }
if ($dups) {
    Write-Result 'WARN' ("疑似重复定义 {0} 个编号（可能为正文引用，需人工判定）" -f $dups.Count)
    $dups | ForEach-Object { Write-Output ("         {0} 出现 {1} 次" -f $_.Name, $_.Count) }
} else {
    Write-Result 'PASS' '未发现同编号重复定义'
}

# ---------- 检查 7：12 个文件的版本行与索引一致性 ----------
Write-Section '检查 7 / 版本行与索引一致性'
$verOk = 0
foreach ($f in $AllFiles) {
    $lines = Read-Doc $f
    $head = ($lines | Select-Object -First 10) -join "`n"
    if ($head -match '\*\*版本\*\*') { $verOk++ } else { Write-Output ("  缺版本行: {0}" -f $f) }
}
Write-Output ("含「**版本**」行: {0}/{1}" -f $verOk, $AllFiles.Count)
if ($verOk -eq $AllFiles.Count) { Write-Result 'PASS' '12/12 文件均有版本行' } else { Write-Result 'FAIL' '存在缺版本行的文件' }

# 00 §2 索引文件名
$idx00 = @()
$h00 = Read-Doc '00-交付物索引.md'
$inSec = $false
foreach ($ln in $h00) {
    if ($ln -match '^##\s*2\.') { $inSec = $true; continue }
    if ($inSec -and $ln -match '^##\s') { break }
    if ($inSec) {
        foreach ($m in [regex]::Matches($ln, '`(\d{2}-[^`]+\.md)`')) { $idx00 += $m.Groups[1].Value }
    }
}
$idx00 = @($idx00 | Sort-Object -Unique)
Write-Output ("00 §2 索引到文件: {0} 个" -f $idx00.Count)
$missing = @($AllFiles | Where-Object { $idx00 -notcontains $_ })
$extra = @($idx00 | Where-Object { $AllFiles -notcontains $_ })
if ($missing.Count -eq 0 -and $extra.Count -eq 0) {
    Write-Result 'PASS' '00 §2 索引与磁盘 12 个文件完全一致'
} else {
    Write-Result 'FAIL' ("索引不一致：缺 {0} 个，多 {1} 个" -f $missing.Count, $extra.Count)
    $missing | ForEach-Object { Write-Output ("         缺: {0}" -f $_) }
    $extra | ForEach-Object { Write-Output ("         多: {0}" -f $_) }
}

# ---------- 检查 8：17 项审计统计（解析 10 §4 表格） ----------
Write-Section '检查 8 / 17 项审计结果统计（解析 10 §4 表）'
$rep = Read-Doc $SelfReport
$inTbl = $false
$counts = @{ '✅' = 0; '⚠️' = 0; '❌' = 0; '❓' = 0 }
$rows = 0
$badRows = @()
foreach ($ln in $rep) {
    if ($ln -match '^\|\s*#\s*\|\s*审计项\s*\|') { $inTbl = $true; continue }
    if ($inTbl -and $ln -match '^\|\s*\d+\s*\|') {
        $cells = $ln.Split('|')
        if ($cells.Count -lt 5) { continue }
        $res = $cells[3].Trim()
        $rows++
        if ($counts.ContainsKey($res)) { $counts[$res]++ } else { $badRows += ("L? 结果='{0}'" -f $res) }
    } elseif ($inTbl -and $ln -notmatch '^\|') {
        break
    }
}
Write-Output ("解析到审计项行: {0}" -f $rows)
Write-Output ("✅ = {0} / ⚠️ = {1} / ❌ = {2} / ❓ = {3}" -f $counts['✅'], $counts['⚠️'], $counts['❌'], $counts['❓'])
$badRows | ForEach-Object { Write-Output ("  未识别结果符号: {0}" -f $_) }
if ($rows -eq 17 -and $badRows.Count -eq 0) {
    Write-Result 'PASS' '表内 17 行且结果符号均合法'
} else {
    Write-Result 'FAIL' '行数不足 17 或存在非法结果符号'
}

# ---------- 检查 9：08 候选池占位行 ----------
Write-Section '检查 9 / 08 候选池是否仍存在占位行'
$lines08 = Read-Doc '08-工作流测试样本清单.md'
$ph = @()
for ($i = 0; $i -lt $lines08.Count; $i++) {
    if ($lines08[$i] -match '^\|\s*[A-HX]-\d\s*\|' -and $lines08[$i] -match '（待|\.\.\.|…|待审查者补充|待补充') {
        $ph += ("L{0}  {1}" -f ($i + 1), $lines08[$i].Trim())
    }
}
Write-Output ("占位行: {0}" -f $ph.Count)
$ph | ForEach-Object { Write-Output ("  {0}" -f $_) }
if ($ph.Count -eq 0) { Write-Result 'PASS' '当前 08 无占位候选行' } else { Write-Result 'WARN' '仍存在占位候选行' }

# ---------- 汇总 ----------
Write-Section '汇总'
Write-Output ("PASS/WARN/INFO 之外的硬性失败(FAIL)数: {0}" -f $script:Issues)
Write-Output ''
Write-Output '再次声明：本脚本只支持「文档一致性」结论。'
Write-Output '它不证明：体系有效、候选项目可用/活跃/成熟、P8 已执行、样本池已通过独立审查。'

if ($OutputPath) {
    # 由调用方通过 Tee-Object 或重定向保存，本参数仅用于提示
    Write-Output ("提示：若需保存，请使用重定向，例如：pwsh -File audit/consistency-audit.ps1 > {0}" -f $OutputPath)
}
