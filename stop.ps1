# Stops only the FurniLink programs (those running from this folder).
$rt = "$PSScriptRoot\runtime"
if (Test-Path "$rt\mariadb\bin\mariadb-admin.exe") { & "$rt\mariadb\bin\mariadb-admin.exe" --no-defaults -h 127.0.0.1 -P 3307 -u root shutdown 2>$null }
Get-Process php, mailpit, mariadbd -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$rt\*" } | Stop-Process -Force
Write-Host 'FurniLink stopped.'