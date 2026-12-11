$r = $PSScriptRoot
& "$r\runtime\php\php.exe" -c "$r\runtime\php\php.ini" "$r\runtime\wp-cli.phar" "--path=$r\site" @args