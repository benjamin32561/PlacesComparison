# Kill leftover AUTOMATED Chrome processes (headless / remote-debugging / places-cdp profiles) older than N minutes.
# Never touches the user's own Chrome (its command line has none of those markers).
# usage: powershell -NoProfile -File reap.ps1 [-Minutes 3]
param([int]$Minutes = 3)
$cut = (Get-Date).AddMinutes(-$Minutes)
$auto = Get-CimInstance Win32_Process | Where-Object {
  $_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'headless|remote-debugging-port|places-cdp' -and $_.CreationDate -lt $cut }
foreach ($p in $auto) { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue }
"reaped $($auto.Count) automated Chrome processes older than $Minutes min"
