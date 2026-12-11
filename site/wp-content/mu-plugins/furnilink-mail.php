<?php
/* Plugin Name: FurniLink mail - real addresses go out through Gmail once GMAIL-LOGIN.txt (project folder, git-ignored)
   has an app password. Otherwise, and always for .test addresses, mail goes to Mailpit (http://localhost:8025). */
const FL_TEST_MAIL = 'orders@furnilink.test';
function fl_gmail() {
    $t = (string) @file_get_contents(dirname(ABSPATH) . '/GMAIL-LOGIN.txt');
    $user = preg_match('/^\s*Email:[ \t]*(\S+)/mi', $t, $m) ? $m[1] : '';
    $pass = preg_match('/^\s*App password:[ \t]*([^\r\n]+)/mi', $t, $m) ? preg_replace('/\s+/', '', $m[1]) : '';
    return $user && $pass ? [$user, $pass] : null;
}
add_filter('wp_mail_from', fn() => FL_TEST_MAIL);
add_filter('wp_mail_from_name', fn() => 'FurniLink');
add_action('phpmailer_init', function ($m) {
    $m->isSMTP(); $m->Timeout = 15;
    $real = array_filter(array_keys($m->getAllRecipientAddresses()), fn($a) => !str_ends_with($a, '.test'));
    $g = $real ? fl_gmail() : null;
    $m->SMTPOptions = [];
    if (!$g) { $m->Host = '127.0.0.1'; $m->Port = 1025; $m->SMTPAuth = false; $m->SMTPSecure = ''; $m->SMTPAutoTLS = false; return; }
    $m->Host = 'smtp.gmail.com'; $m->Port = 587; $m->SMTPSecure = 'tls'; $m->SMTPAuth = true; [$m->Username, $m->Password] = $g;
    $m->SMTPOptions = ['ssl' => ['cafile' => ABSPATH . WPINC . '/certificates/ca-bundle.crt']];
    $m->setFrom($g[0], 'FurniLink'); $m->clearReplyTos(); $m->addReplyTo($g[0], 'FurniLink');
    $m->Body = str_replace(FL_TEST_MAIL, $g[0], $m->Body); $m->AltBody = str_replace(FL_TEST_MAIL, $g[0], $m->AltBody);
}, 99);
add_action('wp_mail_failed', fn($e) => @file_put_contents(dirname(ABSPATH) . '/mail-errors.log', date('c ') . $e->get_error_message() . "\n", FILE_APPEND));