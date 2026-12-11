<?php
// Router for PHP's built-in server: serve real files, send everything else to WordPress.
$root = $_SERVER['DOCUMENT_ROOT'];
$path = urldecode(parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH));
if (strpos($path, '..') === false) {
    $full = $root . $path;
    if (is_file($full)) { return false; }
    if (is_dir($full) && is_file(rtrim($full, '/') . '/index.php') && $path !== '/') {
        if (substr($path, -1) !== '/') { header('Location: ' . $path . '/'); exit; }
        return false;
    }
}
$_SERVER['SCRIPT_NAME'] = $_SERVER['PHP_SELF'] = '/index.php';
$_SERVER['SCRIPT_FILENAME'] = $root . '/index.php';
chdir($root);
require $root . '/index.php';