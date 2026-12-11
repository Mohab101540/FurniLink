<?php
/* FurniLink theme. Store logic stays in WooCommerce; this file styles it and adds the room visualizer. */

const FL_PLACE_LABEL = 'View in your room';
const FL_DELIVERY = 750;      // EGP, keep in step with scripts/setup-store.php
const FL_FREE_OVER = 25000;   // EGP
function fl_egp($n) { return html_entity_decode(wp_strip_all_tags(wc_price($n))); }

add_action('after_setup_theme', function () {
    add_theme_support('title-tag');
    add_theme_support('post-thumbnails');
    add_theme_support('html5', ['search-form', 'gallery', 'caption', 'style', 'script']);
    add_theme_support('woocommerce', ['thumbnail_image_width' => 700, 'single_image_width' => 1100]);
    add_theme_support('wc-product-gallery-zoom');
    add_theme_support('wc-product-gallery-lightbox');
    add_theme_support('wc-product-gallery-slider');
});

add_filter('woocommerce_enqueue_styles', '__return_empty_array');
add_filter('show_admin_bar', '__return_false');
add_filter('document_title_separator', fn() => '|');

function fl_asset($p) { return get_theme_file_uri('assets/' . $p); }
function fl_ver($p) { return (string) @filemtime(get_theme_file_path('assets/' . $p)); }
function fl_room_url($args = []) { return add_query_arg($args, home_url('/room/')); }

add_action('wp_enqueue_scripts', function () {
    wp_dequeue_style('wp-block-library');
    wp_enqueue_style('furnilink', fl_asset('main.css'), [], fl_ver('main.css'));
    wp_enqueue_script('furnilink', fl_asset('main.js'), ['jquery', 'wc-add-to-cart', 'wc-cart-fragments'], fl_ver('main.js'), true);
    wp_localize_script('furnilink', 'FL', ['ajax' => WC_AJAX::get_endpoint('add_to_cart'), 'cart' => wc_get_cart_url()]);
    if (is_page('room')) {
        wp_enqueue_script('furnilink-room', fl_asset('room.js'), ['furnilink'], fl_ver('room.js'), true);
        wp_add_inline_script('furnilink-room', 'window.FLROOM=' . wp_json_encode(fl_room_data()) . ';', 'before');
    }
}, 20);

add_action('wp_head', function () {
    echo '<link rel="icon" type="image/svg+xml" href="' . esc_url(fl_asset('img/icon.svg')) . '">';
    echo '<link rel="preload" as="font" type="font/woff2" crossorigin href="' . esc_url(fl_asset('fonts/familjen.woff2')) . '">';
    if (is_front_page()) echo '<meta name="description" content="FurniLink is furniture you can see in your own room before you buy it.">';
}, 1);

/* ---------- product data helpers ---------- */

/** Colour options of a product: [['id','label','hex','cut','img']], one entry for single-colour products. */
function fl_options(WC_Product $p) {
    $hex = ['Oat' => '#d8cbb6', 'Moss' => '#5d6650', 'Charcoal' => '#45464a', 'Black' => '#24211f', 'Cognac' => '#a35f34'];
    if (!$p->is_type('variable')) {
        return [['id' => $p->get_id(), 'label' => '', 'hex' => '', 'cut' => $p->get_meta('_fl_cut'), 'img' => wp_get_attachment_image_url($p->get_image_id(), 'woocommerce_thumbnail')]];
    }
    $out = [];
    foreach ($p->get_children() as $id) {
        $v = wc_get_product($id);
        if (!$v || !$v->is_purchasable()) continue;
        $label = $v->get_attribute('Colour');
        $out[] = ['id' => $id, 'label' => $label, 'hex' => $hex[$label] ?? '#999', 'cut' => $v->get_meta('_fl_cut'), 'img' => wp_get_attachment_image_url($v->get_image_id(), 'woocommerce_thumbnail')];
    }
    return $out;
}
function fl_dims(WC_Product $p) {
    return sprintf('W %s × D %s × H %s cm', $p->get_width(), $p->get_length(), $p->get_height());
}
function fl_catalogue() { return wc_get_products(['limit' => -1, 'status' => 'publish', 'orderby' => 'menu_order', 'order' => 'ASC']); }

function fl_room_data() {
    $meta = json_decode(file_get_contents(get_theme_file_path('assets/cut/meta.json')), true);
    $items = [];
    foreach (fl_catalogue() as $p) {
        $opts = array_values(array_filter(fl_options($p), fn($o) => isset($meta[$o['cut']])));
        if (!$opts) continue;
        $items[] = ['id' => $p->get_id(), 'sku' => $p->get_sku(), 'name' => $p->get_name(), 'price' => (float) $p->get_price(), 'priceText' => html_entity_decode(wp_strip_all_tags(wc_price($p->get_price()))), 'dims' => fl_dims($p), 'url' => get_permalink($p->get_id()), 'options' => $opts];
    }
    return ['items' => $items, 'meta' => $meta, 'base' => fl_asset('cut/'), 'ajax' => WC_AJAX::get_endpoint('add_to_cart'), 'cart' => wc_get_cart_url(),
        'rooms' => [
            ['key' => 'sunlit', 'name' => 'Sunlit room', 'src' => fl_asset('img/room-sunlit.jpg')],
            ['key' => 'moss', 'name' => 'Green room', 'src' => fl_asset('img/room-moss.jpg')],
            ['key' => 'loft', 'name' => 'Garden room', 'src' => fl_asset('img/room-loft.jpg')],
        ]];
}

/* ---------- header cart count ---------- */
function fl_cart_count() {
    $n = WC()->cart ? WC()->cart->get_cart_contents_count() : 0;
    return '<span class="cart-count" data-n="' . $n . '">' . $n . '</span>';
}
add_filter('woocommerce_add_to_cart_fragments', function ($f) { $f['span.cart-count'] = fl_cart_count(); return $f; });

/* ---------- shop ---------- */
remove_action('woocommerce_sidebar', 'woocommerce_get_sidebar', 10);
remove_action('woocommerce_before_main_content', 'woocommerce_output_content_wrapper', 10);
remove_action('woocommerce_after_main_content', 'woocommerce_output_content_wrapper_end', 10);
remove_action('woocommerce_before_shop_loop', 'woocommerce_result_count', 20);
add_action('woocommerce_before_main_content', function () { echo '<main id="main" class="wrap store">'; }, 10);
add_action('woocommerce_after_main_content', function () { echo '</main>'; }, 10);
add_filter('woocommerce_breadcrumb_defaults', fn($d) => array_merge($d, ['delimiter' => '<span aria-hidden="true">/</span>']));
add_filter('loop_shop_per_page', fn() => 24);
add_filter('woocommerce_catalog_orderby', function ($o) { unset($o['rating'], $o['popularity']); $o['menu_order'] = 'Our selection'; return $o; });

add_action('woocommerce_before_shop_loop', function () {
    $now = get_queried_object();
    $on = $now instanceof WP_Term ? $now->term_id : 0;
    echo '<nav class="filters" aria-label="Filter products"><a href="' . esc_url(wc_get_page_permalink('shop')) . '"' . ($on ? '' : ' aria-current="page"') . '>Everything</a>';
    foreach (['product_cat', 'product_tag'] as $tax) {
        foreach (get_terms(['taxonomy' => $tax, 'hide_empty' => true, 'exclude' => [get_option('default_product_cat')]]) as $t)
            echo '<a class="' . $tax . '" href="' . esc_url(get_term_link($t)) . '"' . ($on === $t->term_id ? ' aria-current="page"' : '') . '>' . esc_html($t->name) . '</a>';
    }
    echo '</nav>';
}, 15);

/* ---------- product page ---------- */
remove_action('woocommerce_after_single_product_summary', 'woocommerce_output_product_data_tabs', 10);
remove_action('woocommerce_after_single_product_summary', 'woocommerce_upsell_display', 15);
remove_action('woocommerce_single_product_summary', 'woocommerce_template_single_meta', 40);
remove_action('woocommerce_single_product_summary', 'woocommerce_template_single_sharing', 50);
remove_action('woocommerce_before_single_product_summary', 'woocommerce_show_product_sale_flash', 10);

add_action('woocommerce_after_add_to_cart_form', function () {
    global $product;
    echo '<a class="place-card" data-place href="' . esc_url(fl_room_url(['item' => $product->get_sku()])) . '"><img src="' . esc_url(fl_asset('img/room-moss-sm.jpg')) . '" alt="" loading="lazy"><span><strong>' . FL_PLACE_LABEL . '</strong>Use a photo of your room, or one of ours</span></a>';
});
add_action('woocommerce_single_product_summary', function () {
    global $product;
    $rows = [];
    $rows['Width'] = $product->get_width() . ' cm';
    $rows['Depth'] = $product->get_length() . ' cm';
    $rows['Height'] = $product->get_height() . ' cm';
    $rows['Material'] = $product->get_attribute('Material');
    if ($c = $product->get_attribute('Colour')) $rows['Colours'] = str_replace(' | ', ', ', $c);
    $rows['Category'] = wp_strip_all_tags(wc_get_product_category_list($product->get_id()));
    $rows['Delivery'] = fl_egp(FL_DELIVERY) . ' anywhere in Egypt, free on orders over ' . fl_egp(FL_FREE_OVER);
    $rows['Payment'] = 'Cash on delivery, InstaPay or mobile wallet';
    echo '<dl class="specs">';
    foreach ($rows as $k => $v) echo '<div><dt>' . esc_html($k) . '</dt><dd>' . esc_html(html_entity_decode($v)) . '</dd></div>';
    echo '</dl>';
}, 45);
add_filter('woocommerce_output_related_products_args', fn($a) => array_merge($a, ['posts_per_page' => 4, 'columns' => 4]));
add_filter('woocommerce_product_related_products_heading', fn() => 'Goes well with');
add_filter('woocommerce_get_availability_text', fn($t, $p) => $p->is_in_stock() ? 'In stock, ready to deliver' : $t, 10, 2);
add_filter('woocommerce_dropdown_variation_attribute_options_args', fn($a) => array_merge($a, ['show_option_none' => 'Choose a colour']));
add_filter('woocommerce_reset_variations_link', '__return_empty_string');

/* ---------- cart and checkout ---------- */
remove_action('woocommerce_cart_collaterals', 'woocommerce_cross_sell_display');
add_filter('woocommerce_cart_needs_shipping_address', '__return_true');
add_filter('woocommerce_ship_to_different_address_checked', '__return_false');
add_filter('woocommerce_enable_order_notes_field', '__return_false');
add_action('woocommerce_cart_actions', function () { echo '<a class="text-link" href="' . esc_url(wc_get_page_permalink('shop')) . '">Continue shopping</a>'; });
add_filter('woocommerce_package_rates', function ($rates) { // free delivery replaces the paid rate once it applies
    $free = array_filter($rates, fn($r) => $r->get_method_id() === 'free_shipping');
    return $free ?: $rates;
});
add_filter('woocommerce_checkout_fields', function ($f) {
    unset($f['billing']['billing_company'], $f['shipping']['shipping_company']);
    $f['billing']['billing_email']['priority'] = 22;
    $f['billing']['billing_email']['class'] = ['form-row-wide'];

    return $f;
});
add_action('woocommerce_review_order_before_payment', function () { echo '<h3 class="pay-title">Payment</h3>'; });
add_filter('woocommerce_thankyou_order_received_text', function ($t, $o) {
    return $o ? sprintf('Thank you, %s. Your order is in, and we sent the receipt to %s.', esc_html($o->get_billing_first_name()), esc_html($o->get_billing_email())) : $t;
}, 10, 2);

/* ---------- digital receipt: used on the confirmation page and in the email ---------- */
add_action('woocommerce_order_item_meta_end', function ($id, $item, $order, $plain = false) {
    $unit = wp_strip_all_tags(wc_price($order->get_item_subtotal($item), ['currency' => $order->get_currency()]));
    echo $plain ? "\nUnit price: " . html_entity_decode($unit) : '<div class="unit-price" style="font-size:13px;color:#6b665c">' . esc_html(html_entity_decode($unit)) . ' each</div>';
}, 10, 4);
add_filter('woocommerce_get_order_item_totals', function ($rows, $order) {
    $rows['fl_status'] = ['label' => 'Order status:', 'value' => wc_get_order_status_name($order->get_status())];
    return $rows;
}, 10, 2);
add_action('woocommerce_order_details_after_order_table', function ($order) {
    if (is_order_received_page()) echo '<p class="receipt-actions"><button type="button" class="button" onclick="print()">Print receipt</button> <a class="button alt-line" href="' . esc_url(wc_get_page_permalink('shop')) . '">Continue shopping</a></p><p class="receipt-contact">Questions about this order? Write to orders@furnilink.test and mention order ' . esc_html($order->get_order_number()) . '.</p>';
});

/* ---------- shared markup ---------- */
function fl_logo() {
    return '<svg class="mark" viewBox="0 0 32 32" aria-hidden="true"><path d="M2 9V2h7M23 2h7v7M30 23v7h-7M9 30H2v-7" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M11 8v9h10M11 17v7M21 17v7M11 13h0" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg><span>FurniLink</span>';
}