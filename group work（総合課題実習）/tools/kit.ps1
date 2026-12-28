# 中身を抜いた配布用 member_kit.zip を作る。使い方：kit.bat
# exercise を配布用の元にするので、誰かの実装が入る前の状態で実行する
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$utf8 = New-Object System.Text.UTF8Encoding $false
$kit = Join-Path $root 'member_kit'
$zip = Join-Path $root 'member_kit.zip'

# 中身を抜いた関数の数を数えて、実装が混ざっていないか確かめる
$want = 0
$blank = 0
foreach ($f in Get-ChildItem -LiteralPath 'exercise' -Filter '*.c') {
    if ($f.Name -like 'member*') { continue }    # ステージには仮実装を入れて配る
    $on = $false      # 番号のコメントを見つけて、} がまだ来ていない
    $in = $false      # { と } の間
    $code = $false
    foreach ($line in [IO.File]::ReadAllLines($f.FullName, $utf8)) {
        if ($line -match '^/\* \[[A-F][0-9]+\] ') { $want++; $on = $true; $in = $false; $code = $false; continue }
        if (-not $on) { continue }
        if (-not $in) { if ($line -match '\{\s*$') { $in = $true }; continue }
        if ($line.StartsWith('}')) { if (-not $code) { $blank++ }; $on = $false; continue }
        # 空行、コメント、最初から書いてある変数の宣言、仮の行は、実装と数えない
        if (-not $line.Trim() -or $line -match '^\s*/\*' -or $line -match '^\s+(volatile )?short \w+( = \w+)?;\s*$' -or $line.Contains('この行を消す')) { continue }
        $code = $true
    }
}
if ($want -eq 0 -or $want -ne $blank) {
    Write-Host "exercise に実装が入っています（空 $blank 個 / 全部 $want 個）。配布用は作りません"
    exit 1
}

foreach ($old in $kit, $zip) { if (Test-Path -LiteralPath $old) { Remove-Item -LiteralPath $old -Recurse -Force } }
foreach ($d in 'docs/images', 'vs2022') { [void][IO.Directory]::CreateDirectory((Join-Path $kit $d)) }
foreach ($d in 'exercise', 'include', 'test') { Copy-Item -LiteralPath $d -Destination $kit -Recurse }
foreach ($d in 'docs/roles', 'docs/print') { Copy-Item -LiteralPath $d -Destination (Join-Path $kit 'docs') -Recurse }
foreach ($f in 'exercise.sln', 'exercise.vcxproj') { Copy-Item -LiteralPath "vs2022/$f" -Destination (Join-Path $kit 'vs2022') }
Copy-Item -Path 'docs/images/*.svg' -Destination (Join-Path $kit 'docs/images')
Copy-Item -LiteralPath 'docs/member_readme.md' -Destination (Join-Path $kit 'README.md')

# 発表資料（06）はプロトタイプの一部を含むので入れない
foreach ($f in Get-ChildItem -Path 'docs/0[1-5]_*.md') {
    $t = [IO.File]::ReadAllText($f.FullName, $utf8)
    $t = $t.Replace(' ｜ [次の文書：発表資料 →](06_presentation.md)', '')
    [IO.File]::WriteAllText((Join-Path $kit "docs/$($f.Name)"), $t, $utf8)
}

Compress-Archive -LiteralPath $kit -DestinationPath $zip
Remove-Item -LiteralPath $kit -Recurse -Force
Write-Host "member_kit.zip を作りました（中身を抜いた項目 $blank 個）"
