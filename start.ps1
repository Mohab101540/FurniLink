# Starts FurniLink: database, email inbox and web server. Run:  powershell -ExecutionPolicy Bypass -File start.ps1
param([switch]$NoBrowser)
$r = $PSScriptRoot; $rt = "$r\runtime"; $pids = @()
function Test-Port($p) { $c = New-Object Net.Sockets.TcpClient; try { $c.Connect('127.0.0.1', $p); $true } catch { $false } finally { $c.Dispose() } }
function Start-Part($name, $port, $exe, $argList) {
  if (Test-Port $port) { Write-Host "$name already running (port $port)"; return }
  $p = Start-Process $exe -ArgumentList $argList -WorkingDirectory $rt -WindowStyle Hidden -PassThru
  $script:pids += $p.Id
  for ($i = 0; $i -lt 60; $i++) { if (Test-Port $port) { Write-Host "$name started"; return }; Start-Sleep -Milliseconds 500 }
  Write-Warning "$name did not start on port $port"
}
Start-Part 'Database' 3307 "$rt\mariadb\bin\mariadbd.exe" "--no-defaults --basedir=`"$rt\mariadb`" --datadir=`"$rt\data`" --port=3307 --bind-address=127.0.0.1 --innodb-buffer-pool-size=128M"
Start-Part 'Email inbox' 8025 "$rt\mailpit\mailpit.exe" "--listen 127.0.0.1:8025 --smtp 127.0.0.1:1025 --database `"$rt\mailpit\mail.db`" --disable-version-check"
Start-Part 'Website' 8080 "$rt\php\php.exe" "-c `"$rt\php\php.ini`" -S 127.0.0.1:8080 -t `"$r\site`" `"$rt\router.php`""
if ($pids) { $pids | Set-Content "$rt\pids.txt" }
Write-Host "`nStore      http://localhost:8080`nDashboard  http://localhost:8080/wp-admin`nEmails     http://localhost:8025"
if (-not $NoBrowser) { Start-Process 'http://localhost:8080' }