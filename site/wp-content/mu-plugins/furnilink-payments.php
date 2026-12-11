<?php
/* Plugin Name: FurniLink Egyptian payments — InstaPay and mobile wallet. Orders wait "On hold" until the merchant confirms the transfer. */
add_action('plugins_loaded', function () {
    if (!class_exists('WC_Payment_Gateway')) return;
    abstract class FL_Transfer_Gateway extends WC_Payment_Gateway {
        public function __construct() {
            $this->has_fields = false; $this->init_form_fields(); $this->init_settings();
            $this->enabled = $this->get_option('enabled'); $this->title = $this->get_option('title'); $this->description = $this->get_option('description');
            add_action('woocommerce_update_options_payment_gateways_' . $this->id, [$this, 'process_admin_options']);
            add_action('woocommerce_thankyou_' . $this->id, fn() => print '<p class="pay-note">' . esc_html($this->get_option('instructions')) . '</p>');
            add_action('woocommerce_email_before_order_table', function ($order, $admin, $plain) {
                if (!$admin && $order->get_payment_method() === $this->id && $order->has_status('on-hold')) echo $plain ? $this->get_option('instructions') . "\n\n" : '<p>' . esc_html($this->get_option('instructions')) . '</p>';
            }, 10, 3);
        }
        abstract protected function defaults();
        public function init_form_fields() {
            $d = $this->defaults();
            $this->form_fields = [
                'enabled' => ['title' => 'Enabled', 'type' => 'checkbox', 'label' => 'Show at checkout', 'default' => 'yes'],
                'title' => ['title' => 'Name', 'type' => 'text', 'default' => $d[0]],
                'description' => ['title' => 'Checkout text', 'type' => 'textarea', 'default' => $d[1]],
                'instructions' => ['title' => 'Text on the receipt', 'type' => 'textarea', 'default' => $d[2]],
            ];
        }
        public function process_payment($id) {
            $o = wc_get_order($id);
            $o->update_status('on-hold', 'Waiting for the customer\'s ' . $this->title . ' transfer.');
            WC()->cart->empty_cart();
            return ['result' => 'success', 'redirect' => $this->get_return_url($o)];
        }
    }
    class FL_InstaPay extends FL_Transfer_Gateway {
        public $id = 'fl_instapay'; public $method_title = 'InstaPay'; public $method_description = 'Bank transfer through InstaPay. You confirm it by moving the order to Processing.';
        protected function defaults() { return ['InstaPay', 'Transfer from any Egyptian bank with the InstaPay app. We prepare your order once the transfer arrives.', 'Demo store: please do not send money. In a live store our InstaPay address would appear here.']; }
    }
    class FL_Wallet extends FL_Transfer_Gateway {
        public $id = 'fl_wallet'; public $method_title = 'Mobile wallet'; public $method_description = 'Vodafone Cash, Orange Cash, e& money or WE Pay. You confirm it by moving the order to Processing.';
        protected function defaults() { return ['Mobile wallet', 'Pay with Vodafone Cash, Orange Cash, e& money or WE Pay. We prepare your order once the transfer arrives.', 'Demo store: please do not send money. In a live store our wallet number would appear here.']; }
    }
});
add_filter('woocommerce_payment_gateways', fn($g) => array_merge($g, ['FL_InstaPay', 'FL_Wallet']));
add_filter('woocommerce_get_country_locale', function ($l) { // Egyptian addresses: governorate required, postcode optional
    $l['EG'] = ['postcode' => ['required' => false, 'priority' => 95], 'state' => ['label' => 'Governorate', 'required' => true], 'city' => ['label' => 'City or area']];
    return $l;
});
add_filter('woocommerce_default_address_fields', function ($f) { $f['postcode']['required'] = false; return $f; });
add_action('woocommerce_after_checkout_validation', function ($d, $e) {
    $p = preg_replace('/\D/', '', $d['billing_phone'] ?? '');
    if ($p && !preg_match('/^(0020|20)?0?1[0125]\d{8}$/', $p)) $e->add('validation', 'Enter an Egyptian mobile number, such as 010 1234 5678.', ['id' => 'billing_phone']);
}, 10, 2);
// The WooCommerce dashboard rewrites the saved gateway order, so fix it here: cash on delivery first.
add_filter('woocommerce_available_payment_gateways', fn($g) => array_merge(array_intersect_key(['cod' => 1, 'fl_instapay' => 1, 'fl_wallet' => 1], $g), $g), 99);
