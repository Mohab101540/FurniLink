<?php
/* Run with:  .\wp.ps1 eval-file scripts\setup-store.php   — safe to run again; it updates by SKU. */
require_once ABSPATH . 'wp-admin/includes/image.php'; require_once ABSPATH . 'wp-admin/includes/file.php'; require_once ABSPATH . 'wp-admin/includes/media.php';
$SRC = str_replace('\\', '/', dirname(ABSPATH, 1)) . '/assets-src/out';
switch_theme('furnilink');

/* settings */
foreach ([
    'blogdescription' => 'See it. Place it. Love it.', 'permalink_structure' => '/%postname%/', 'timezone_string' => 'Africa/Cairo',
    'woocommerce_coming_soon' => 'no', 'woocommerce_currency' => 'EGP', 'woocommerce_currency_pos' => 'left_space', 'woocommerce_price_num_decimals' => '0', 'woocommerce_default_country' => 'EG:EGC', 'woocommerce_allowed_countries' => 'specific', 'woocommerce_specific_allowed_countries' => ['EG'], 'woocommerce_calc_taxes' => 'no',
    'woocommerce_default_customer_address' => 'base', 'woocommerce_dimension_unit' => 'cm', 'woocommerce_weight_unit' => 'kg', 'woocommerce_enable_guest_checkout' => 'yes',
    'woocommerce_checkout_phone_field' => 'required', 'woocommerce_enable_coupons' => 'no', 'woocommerce_enable_reviews' => 'no', 'woocommerce_allow_tracking' => 'no', 'woocommerce_task_list_hidden' => 'yes',
    'woocommerce_show_marketplace_suggestions' => 'no', 'woocommerce_manage_stock' => 'yes', 'woocommerce_cart_redirect_after_add' => 'no', 'woocommerce_enable_ajax_add_to_cart' => 'yes',
    'woocommerce_store_address' => 'FurniLink (university project)', 'woocommerce_email_from_name' => 'FurniLink', 'woocommerce_email_from_address' => 'orders@furnilink.test',
    'woocommerce_email_base_color' => '#4d5741', 'woocommerce_email_background_color' => '#efe9df', 'woocommerce_email_body_background_color' => '#ffffff', 'woocommerce_email_text_color' => '#2a2723', 'woocommerce_email_footer_text_color' => '#6b655b',
    'woocommerce_email_header_image' => content_url('themes/furnilink/assets/img/email-logo.png'),
    'woocommerce_email_footer_text' => "FurniLink. See it. Place it. Love it.<br>Questions about your order? orders@furnilink.test<br>University project: no money was charged and nothing will be delivered.",
    'woocommerce_onboarding_profile' => ['skipped' => true, 'completed' => true],
    'woocommerce_customer_processing_order_settings' => ['enabled' => 'yes', 'subject' => 'Your FurniLink receipt for order #{order_number}', 'heading' => 'Thank you for your order', 'additional_content' => 'Keep this email as your receipt. Need help? Reply to orders@furnilink.test and mention order #{order_number}.', 'email_type' => 'html'],
    'woocommerce_new_order_settings' => ['enabled' => 'yes', 'recipient' => 'orders@furnilink.test', 'subject' => 'New FurniLink order #{order_number}', 'heading' => 'New order #{order_number}', 'email_type' => 'html', 'additional_content' => ''],
    'woocommerce_cod_settings' => ['enabled' => 'yes', 'title' => 'Cash on delivery', 'description' => 'Pay in cash when your furniture arrives. This is a university demo, so nothing is delivered or charged.', 'instructions' => '', 'enable_for_methods' => [], 'enable_for_virtual' => 'yes'],
    'woocommerce_customer_on_hold_order_settings' => ['enabled' => 'yes', 'subject' => 'Your FurniLink receipt for order #{order_number}', 'heading' => 'Thank you for your order', 'additional_content' => 'Keep this email as your receipt. Need help? Write to orders@furnilink.test and mention order #{order_number}.', 'email_type' => 'html'],
    'woocommerce_gateway_order' => ['cod' => 0, 'fl_instapay' => 1, 'fl_wallet' => 2],
] as $k => $v) update_option($k, $v);
delete_transient('_wc_activation_redirect');

/* delivery */
$zone = new WC_Shipping_Zone(0);
if (!$zone->get_shipping_methods()) { $zone->add_shipping_method('flat_rate'); $zone->add_shipping_method('free_shipping'); }
foreach ($zone->get_shipping_methods() as $m) update_option("woocommerce_{$m->id}_{$m->instance_id}_settings", $m->id === 'flat_rate'
    ? ['title' => 'Home delivery', 'tax_status' => 'none', 'cost' => '750']
    : ['title' => 'Free home delivery', 'requires' => 'min_amount', 'min_amount' => '25000', 'ignore_discounts' => 'no']);
WC_Cache_Helper::get_transient_version('shipping', true);

/* pages */
function fl_page($slug, $title, $content = '') {
    $p = get_page_by_path($slug); $d = ['post_type' => 'page', 'post_status' => 'publish', 'post_name' => $slug, 'post_title' => $title, 'post_content' => $content, 'comment_status' => 'closed'];
    if ($p) $d['ID'] = $p->ID; return $p ? wp_update_post($d) : wp_insert_post($d);
}
WC_Install::create_pages();
wp_update_post(['ID' => wc_get_page_id('cart'), 'post_title' => 'Your cart', 'post_content' => '[woocommerce_cart]']);
wp_update_post(['ID' => wc_get_page_id('checkout'), 'post_title' => 'Checkout', 'post_content' => '[woocommerce_checkout]']);
wp_update_post(['ID' => wc_get_page_id('shop'), 'post_title' => 'Furniture']);
$home = fl_page('home', 'Home'); fl_page('about', 'About us'); update_option('wp_page_for_privacy_policy', fl_page('privacy-policy', 'Privacy', '<div style="max-width:62ch"><p>FurniLink is a university project that runs on one computer. When you place a test order we store your name, email, phone and address so the order appears in our WooCommerce dashboard. We do not share it.</p><p>Photos you open in View in your room stay in your browser. They are never uploaded.</p><p>No payment details are collected, and no money is charged.</p></div>')); fl_page('room', 'View in your room');
update_option('show_on_front', 'page'); update_option('page_on_front', $home); update_option('blogname', 'FurniLink');
foreach (['hello-world' => 'post', 'sample-page' => 'page'] as $s => $t) if ($x = get_page_by_path($s, OBJECT, $t)) wp_delete_post($x->ID, true);

/* images */
function fl_img($path, $title) {
    global $wpdb; $key = basename($path) . ':' . filemtime($path);
    if ($id = $wpdb->get_var($wpdb->prepare("SELECT post_id FROM $wpdb->postmeta WHERE meta_key='_fl_src' AND meta_value=%s", $key))) return (int) $id;
    $tmp = wp_tempnam(basename($path)); copy($path, $tmp);
    $id = media_handle_sideload(['name' => sanitize_title($title) . '-' . basename($path), 'tmp_name' => $tmp], 0, $title);
    if (is_wp_error($id)) { WP_CLI::warning($id->get_error_message()); return 0; }
    update_post_meta($id, '_fl_src', $key); update_post_meta($id, '_wp_attachment_image_alt', $title); return $id;
}
function fl_term($name, $tax) { $t = term_exists($name, $tax) ?: wp_insert_term($name, $tax); return (int) $t['term_id']; }
function fl_attr($name, array $values, $variation, $pos) {
    $a = new WC_Product_Attribute(); $a->set_name($name); $a->set_options($values); $a->set_visible(true); $a->set_variation($variation); $a->set_position($pos); return $a;
}

/* catalogue: [sku, name, price, category, room, W, D, H, material, colours => render key, lifestyle, short, long] */
$items = [
 ['FL-SOFA','Halden L-Shaped Sofa',48500,'Seating','Living room',283,177,95,'Linen-blend upholstery, solid walnut legs',['Oat'=>'sofa__oat','Moss'=>'sofa__moss','Charcoal'=>'sofa__charcoal'],'sofa','A three-seat corner sofa with a full-length chaise, deep cushions and walnut legs that keep it off the floor.'],
 ['FL-COFFEE','Tessel Coffee Table',9800,'Tables','Living room',120,60,39,'Cast concrete top, solid oak frame',['Concrete and oak'=>'modern_coffee_table_01'],'coffee','Cast concrete, inlaid with oak at two corners. Low enough to see over and heavy enough to stay put.'],
 ['FL-DINING','Norr Dining Table',26500,'Tables','Dining room',200,90,74,'White oak veneer top, solid oak legs',['White oak'=>'dining'],'dining','A Scandinavian table for six with rounded corners and slim legs that splay out of the way of your knees.'],
 ['FL-ARMCHAIR','Aldo Accent Chair',14900,'Seating','Living room',82,99,102,'Full-grain leather, solid ash frame',['Cognac'=>'modern_arm_chair_01__cognac','Black'=>'modern_arm_chair_01__black'],'armchair','Loose leather cushions in an open ash frame. Upright enough to read in, deep enough to fall asleep in.'],
 ['FL-SHELF','Kubo Wooden Bookshelf',12500,'Storage','Study',108,37,156,'Oak veneer, painted drawer fronts',['Natural oak'=>'wooden_display_shelves_01'],'shelf','Nine open cubes and three drawers. Open at the back, so it can also divide a room.'],
 ['FL-LOUNGE','Marlow Lounge Chair',22900,'Seating','Study',101,119,117,'Top-grain leather, moulded oak shell, steel base',['Chestnut'=>'mid_century_lounge_chair'],'lounge','A mid-century swivel chair with a moulded oak shell and leather that softens with use.'],
 ['FL-SIDEBOARD','Strand Sideboard',24500,'Storage','Dining room',244,52,68,'Walnut veneer, oak slats, steel feet',['Walnut'=>'modern_wooden_cabinet'],'sideboard','Slatted sliding doors hide the cables and the clutter. Long enough for a 75-inch screen.'],
 ['FL-SIDE','Nook Side Table',4900,'Tables','Living room',55,45,55,'Solid oak',['Natural oak'=>'side_table_01'],'side','Three oak shelves in half a square metre. Fits beside the Halden sofa or your bed.'],
];
foreach ($items as $i => [$sku,$name,$price,$cat,$room,$w,$d,$h,$mat,$cols,$life,$short]) {
    $id = wc_get_product_id_by_sku($sku); $multi = count($cols) > 1;
    $p = $id ? wc_get_product($id) : ($multi ? new WC_Product_Variable() : new WC_Product_Simple());
    $p->set_name($name); $p->set_slug(sanitize_title($name)); $p->set_sku($sku); $p->set_status('publish'); $p->set_menu_order($i); $p->set_featured($i < 4);
    $p->set_short_description($short); $p->set_description("$short Measures $w cm wide, $d cm deep and $h cm high. Made from: " . lcfirst($mat) . '.');
    $p->set_width($w); $p->set_length($d); $p->set_height($h); $p->set_reviews_allowed(false);
    $p->set_category_ids([fl_term($cat, 'product_cat')]); $p->set_tag_ids([fl_term($room, 'product_tag')]);
    $p->set_attributes([fl_attr('Colour', array_keys($cols), $multi, 0), fl_attr('Material', [$mat], false, 1)]);
    $first = reset($cols);
    $p->set_image_id(fl_img("$SRC/cat/{$first}_a.jpg", $name));
    $p->set_gallery_image_ids([fl_img("$SRC/life/$life.jpg", "$name in a room"), fl_img("$SRC/cat/{$first}_b.jpg", "$name, side view")]);
    if ($multi) { $p->set_default_attributes(['colour' => array_key_first($cols)]); }
    else { $p->set_regular_price($price); $p->set_manage_stock(true); $p->set_stock_quantity(25); $p->update_meta_data('_fl_cut', $first); }
    $id = $p->save();
    if ($multi) {
        $have = []; foreach ($p->get_children() as $c) { $v = wc_get_product($c); $have[$v->get_attribute('Colour')] = $v; }
        $n = 0; foreach ($cols as $label => $key) {
            $v = $have[$label] ?? new WC_Product_Variation(); $v->set_parent_id($id); $v->set_attributes(['colour' => $label]); $v->set_sku("$sku-" . strtoupper(substr($label, 0, 3)));
            $v->set_regular_price($price); $v->set_manage_stock(true); $v->set_stock_quantity(12); $v->set_menu_order($n++); $v->set_status('publish');
            $v->set_image_id(fl_img("$SRC/cat/{$key}_a.jpg", "$name, $label")); $v->update_meta_data('_fl_cut', $key); $v->save();
        }
        WC_Product_Variable::sync($id);
    }
    WP_CLI::log("$sku #$id $name");
}
flush_rewrite_rules();
WP_CLI::success('Store ready.');