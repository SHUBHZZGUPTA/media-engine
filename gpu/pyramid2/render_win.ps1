# BHUGOL Great Pyramid Short: render EN + HI on this laptop's GPU. Run in PowerShell:
#   powershell -ExecutionPolicy Bypass -File render_win.ps1
# Work folder: %USERPROFILE%\CLAUDE\pyramid_render  (videos land in .\out)
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$W = Join-Path $env:USERPROFILE 'CLAUDE\pyramid_render'; New-Item -ItemType Directory -Force -Path $W, "$W\out", "$W\tools" | Out-Null
Set-Location $W
$RAW = 'https://raw.githubusercontent.com/SHUBHZZGUPTA/media-engine/main/gpu/pyramid2'
function Log($m) { $l = "[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $m; Write-Host $l; Add-Content "$W\out\progress.log" $l }
Log 'start'
# --- Node (portable if not installed) ---
$node = (Get-Command node -ErrorAction SilentlyContinue).Source
if (-not $node) {
  if (-not (Test-Path "$W\tools\node\node.exe")) { Log 'downloading portable Node 22 (nodejs.org, ~32 MB)'
    Invoke-WebRequest -UseBasicParsing 'https://nodejs.org/dist/v22.12.0/node-v22.12.0-win-x64.zip' -OutFile "$W\tools\node.zip"
    Expand-Archive "$W\tools\node.zip" "$W\tools" -Force; Rename-Item "$W\tools\node-v22.12.0-win-x64" 'node' }
  $env:Path = "$W\tools\node;$env:Path"; $node = "$W\tools\node\node.exe" }
Log "node $(& $node -v)"
# --- ffmpeg (portable) ---
$ff = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source
if (-not $ff) { $ff = "$W\tools\ffmpeg\bin\ffmpeg.exe"
  if (-not (Test-Path $ff)) { Log 'downloading ffmpeg (BtbN GitHub build, ~140 MB)'
    Invoke-WebRequest -UseBasicParsing 'https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip' -OutFile "$W\tools\ff.zip"
    Expand-Archive "$W\tools\ff.zip" "$W\tools" -Force; Rename-Item "$W\tools\ffmpeg-master-latest-win64-gpl" 'ffmpeg' } }
Log "ffmpeg $ff"
# --- Chrome ---
$chrome = @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe", "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $chrome) { throw 'Google Chrome not found' }
Log "chrome $chrome"
# --- source (the built pages, from the repo) ---
if (-not (Test-Path "$W\web\hf_hi\index.html")) { Log 'downloading the video build (~96 MB)'
  $o = [IO.File]::Create("$W\src.tgz")
  foreach ($p in 'pyramid2.tgz.part00', 'pyramid2.tgz.part01') { Invoke-WebRequest -UseBasicParsing "$RAW/$p" -OutFile "$W\$p"; $b = [IO.File]::ReadAllBytes("$W\$p"); $o.Write($b, 0, $b.Length) }
  $o.Close()
  $h = (Get-FileHash "$W\src.tgz" -Algorithm SHA256).Hash.ToLower()
  if ($h -ne 'a813f34e07ea555d792cf983fef6b8db256429f503154368094d3a31dd9f6dd2') { throw "source checksum mismatch $h" }
  New-Item -ItemType Directory -Force -Path "$W\web" | Out-Null; tar -xzf "$W\src.tgz" -C "$W\web"; Log 'source ok' }
Invoke-WebRequest -UseBasicParsing "$RAW/render_win.mjs" -OutFile "$W\render_win.mjs"
if (-not (Test-Path "$W\node_modules\puppeteer-core")) { Log 'npm install puppeteer-core'
  '{"name":"pr","private":true,"type":"module"}' | Set-Content "$W\package.json"
  $ErrorActionPreference = 'Continue'; & (Join-Path (Split-Path $node) 'npm.cmd') install --no-audit --no-fund puppeteer-core@23.11.1 2>&1 | Out-Null; $ErrorActionPreference = 'Stop' }
# --- render ---
foreach ($L in @(@('en', 73.058), @('hi', 70.525))) {
  $lang = $L[0]; $out = "$W\out\pyramid_$lang.mp4"
  if (Test-Path $out) { Log "$lang already rendered"; continue }
  Log "render $lang"
  $ErrorActionPreference = 'Continue'
  & $node "$W\render_win.mjs" "$W\web\hf_$lang" $out $L[1] 2 $chrome $ff "$W\out\stills_$lang" 2>&1 | ForEach-Object { Log $_ }
  $ErrorActionPreference = 'Stop'
  if (-not (Test-Path $out)) { throw "render $lang failed" }
}
Log 'ALL DONE'
