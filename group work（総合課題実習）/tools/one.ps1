# 1 つの関数だけを採点する。使い方：one.bat B4
# プロトタイプ（src）の中の 1 つの関数を、exercise の中身に入れ替えてテストする
param([string]$Id)
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$root = (Get-Location).ProviderPath
$utf8 = New-Object System.Text.UTF8Encoding $false
$mods = 'output', 'button', 'song', 'player', 'app', 'lamp'

# 番号のコメント（例：/* [B4] …）のすぐ下にある { と } の間の位置を返す。なければ $null
function Find-Body([string]$text, [string]$id) {
    $o = [StringComparison]::Ordinal
    $i = $text.IndexOf("/* [$id] ", $o)
    if ($i -lt 0) { return $null }
    $i = $text.IndexOf('*/', $i, $o)
    if ($i -lt 0) { return $null }
    $i = $text.IndexOf('{', $i)
    if ($i -lt 0) { return $null }
    $j = $text.IndexOf("`n}", $i, $o)    # 行の先頭にある }
    if ($j -lt 0) { return $null }
    return @(($i + 1), $j)
}

function Test-One([string]$id) {
    $id = $id.Trim().ToUpperInvariant()
    if ($id -eq 'E13') { Write-Host 'E13 は実機で時間を測る関数です'; return 2 }
    if ($id -notmatch '^([A-F][0-9]{1,2}|H[1-6])$') { Write-Host '番号は B4 のように入力します'; return 2 }
    $out = Join-Path $root 'build_one'
    [void][IO.Directory]::CreateDirectory($out)
    $found = $false
    foreach ($m in $mods) {
        $src = [IO.File]::ReadAllText((Join-Path $root "src/$m.c"), $utf8)
        $ex = [IO.File]::ReadAllText((Join-Path $root "exercise/$m.c"), $utf8)
        $a = Find-Body $src $id
        if ($a) {
            $b = Find-Body $ex $id
            if (-not $b) { Write-Host "exercise/$m.c で $id が見つかりません。番号のコメント（/* [$id] …）と、行の先頭の } を確かめてください"; return 2 }
            $src = $src.Substring(0, $a[0]) + $ex.Substring($b[0], $b[1] - $b[0]) + $src.Substring($a[1])
            $found = $true
        }
        [IO.File]::WriteAllText((Join-Path $out "$m.c"), $src, $utf8)
    }
    # ステージ（H1〜H6）は、ファイルごと exercise のものを使う
    foreach ($n in 1..6) {
        $dir = 'src'
        if ($id -eq "H$n") { $dir = 'exercise'; $found = $true }
        Copy-Item -LiteralPath (Join-Path $root "$dir/member$n.c") -Destination $out -Force
    }
    if (-not $found) { Write-Host "$id という番号はありません"; return 2 }

    $files = @('test/test.c', 'src/pin.c', 'src/stage.c') + ($mods | ForEach-Object { "build_one/$_.c" }) + (1..6 | ForEach-Object { "build_one/member$_.c" })
    $log = & cl /nologo /utf-8 /W3 /DPC_TEST /Iinclude /Fobuild_one/ /Febuild_one/test.exe $files
    if ($LASTEXITCODE -ne 0) {
        $log | Where-Object { $_ -match 'error' } | ForEach-Object { Write-Host $_ }
        Write-Host "NG  $id  ビルドできません"
        return 1
    }
    $result = & (Join-Path $out 'test.exe') $id
    $code = $LASTEXITCODE
    $result | Where-Object { $_ -notmatch '^----' } | ForEach-Object { Write-Host $_ }
    return $code
}

if ($Id) { exit (Test-One $Id) }
while ($true) {
    $line = Read-Host '採点する番号（例：B4。終わるときは何も入れずに Enter）'
    if (-not $line) { break }
    [void](Test-One $line)
}
