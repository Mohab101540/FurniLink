# One-time setup after cloning. Downloads PHP, MariaDB, Mailpit, WordPress and WooCommerce into this folder and builds the store.
# Run:  powershell -ExecutionPolicy Bypass -File setup.ps1
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$r = $PSScriptRoot; $rt = "$r\runtime"; $dl = "$rt\_downloads"
New-Item -ItemType Directory -Force $dl, "$rt\tmp" | Out-Null
function Get-Pkg($url, $name) { if (-not (Test-Path "$dl\$name")) { Write-Host "Downloading $name"; & curl.exe -sSL --fail -A asset-client -o "$dl\$name" $url; if ($LASTEXITCODE) { throw "Could not download $url" } } }
try { Get-Pkg 'https://downloads.php.net/~windows/releases/php-8.3.37-nts-Win32-vs16-x64.zip' 'php.zip' } catch { Get-Pkg 'https://downloads.php.net/~windows/releases/archives/php-8.3.37-nts-Win32-vs16-x64.zip' 'php.zip' }
Get-Pkg 'https://archive.mariadb.org/mariadb-11.4.14/winx64-packages/mariadb-11.4.14-winx64.zip' 'mariadb.zip'
Get-Pkg 'https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar' 'wp-cli.phar'
Get-Pkg 'https://github.com/axllent/mailpit/releases/latest/download/mailpit-windows-amd64.zip' 'mailpit.zip'
Get-Pkg 'https://wordpress.org/wordpress-7.2.zip' 'wordpress.zip'
Get-Pkg 'https://downloads.wordpress.org/plugin/woocommerce.11.3.1.zip' 'woocommerce.zip'

foreach ($p in 'php', 'mailpit') { if (-not (Test-Path "$rt\$p")) { New-Item -ItemType Directory -Force "$rt\$p" | Out-Null; tar -xf "$dl\$p.zip" -C "$rt\$p" } }
if (-not (Test-Path "$rt\mariadb")) { tar -xf "$dl\mariadb.zip" -C $rt; Rename-Item "$rt\mariadb-11.4.14-winx64" 'mariadb' }
Copy-Item "$dl\wp-cli.phar" "$rt\wp-cli.phar" -Force; Copy-Item "$r\scripts\router.php" "$rt\router.php" -Force
if (-not (Test-Path "$r\site\wp-load.php")) { tar -xf "$dl\wordpress.zip" -C $rt; robocopy "$rt\wordpress" "$r\site" /E /XC /XN /XO /NFL /NDL /NJH /NJS | Out-Null; Remove-Item -Recurse -Force "$rt\wordpress" }
if (-not (Test-Path "$r\site\wp-content\plugins\woocommerce")) { tar -xf "$dl\woocommerce.zip" -C "$r\site\wp-content\plugins" }

$ext = 'mysqli', 'pdo_mysql', 'curl', 'gd', 'intl', 'mbstring', 'openssl', 'zip', 'fileinfo', 'exif' | ForEach-Object { "extension=$_" }
$ini = (Get-Content "$rt\php\php.ini-development" -Raw) + "`r`n[furnilink]`r`nextension_dir=`"$rt\php\ext`"`r`n" + ($ext -join "`r`n") + "`r`nzend_extension=opcache`r`nopcache.enable=1`r`nopcache.max_accelerated_files=20000`r`nrealpath_cache_size=4096K`r`nmemory_limit=512M`r`nupload_max_filesize=32M`r`npost_max_size=32M`r`nmax_execution_time=180`r`ndisplay_errors=Off`r`nlog_errors=On`r`nerror_log=`"$rt\php-error.log`"`r`nsys_temp_dir=`"$rt\tmp`"`r`nupload_tmp_dir=`"$rt\tmp`"`r`nSMTP=127.0.0.1`r`nsmtp_port=1025`r`n"
[IO.File]::WriteAllText("$rt\php\php.ini", $ini)
if (-not (Test-Path "$rt\data")) { & "$rt\mariadb\bin\mariadb-install-db.exe" "--datadir=$rt\data" | Out-Null }
& "$r\start.ps1" -NoBrowser
cmd /c "`"$rt\mariadb\bin\mariadb.exe`" --no-defaults -h 127.0.0.1 -P 3307 -u root -e `"CREATE DATABASE IF NOT EXISTS furnilink CHARACTER SET utf8mb4`" 2>nul"

$wp = "$r\wp.ps1"
if (-not (Test-Path "$r\site\wp-config.php")) {
  & $wp config create --dbname=furnilink --dbuser=root --dbhost=127.0.0.1:3307 --skip-check
  & $wp config set DISABLE_WP_CRON true --raw; & $wp config set AUTOMATIC_UPDATER_DISABLED true --raw
  $pw = -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 16 | ForEach-Object { [char]$_ })
  & $wp core install --url=http://localhost:8080 --title=FurniLink --admin_user=merchant "--admin_password=$pw" --admin_email=orders@furnilink.test --skip-email
  [IO.File]::WriteAllText("$r\MERCHANT-LOGIN.txt", "FurniLink merchant dashboard (local test install only)`r`nhttp://localhost:8080/wp-admin`r`nUsername: merchant`r`nPassword: $pw`r`n")
  & $wp plugin activate woocommerce
}
& $wp eval-file "$r\scripts\setup-store.php"
Write-Host "`nDone. Store: http://localhost:8080   Dashboard login: MERCHANT-LOGIN.txt"