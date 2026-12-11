<?php
/* Plugin Name: FurniLink mail — delivers all store email to the local Mailpit inbox (http://localhost:8025). */
add_action('phpmailer_init', function ($m) {
    $m->isSMTP(); $m->Host = '127.0.0.1'; $m->Port = 1025; $m->SMTPAuth = false; $m->SMTPAutoTLS = false;
});
add_filter('wp_mail_from', fn() => 'orders@furnilink.test');
add_filter('wp_mail_from_name', fn() => 'FurniLink');