<footer class="site-foot">
  <div class="wrap">
    <div class="foot-brand">
      <a class="logo" href="<?php echo esc_url(home_url('/')); ?>"><?php echo fl_logo(); ?></a>
      <p>See it. Place it. Love it.</p>
    </div>
    <nav aria-label="Shop"><h2>Shop</h2>
      <a href="<?php echo esc_url(wc_get_page_permalink('shop')); ?>">All furniture</a>
      <?php foreach (get_terms(['taxonomy' => 'product_cat', 'hide_empty' => true, 'exclude' => [get_option('default_product_cat')]]) as $t) echo '<a href="' . esc_url(get_term_link($t)) . '">' . esc_html($t->name) . '</a>'; ?>
    </nav>
    <nav aria-label="FurniLink"><h2>FurniLink</h2>
      <a href="<?php echo esc_url(home_url('/about/')); ?>">About us</a>
      <a href="<?php echo esc_url(fl_room_url()); ?>"><?php echo FL_PLACE_LABEL; ?></a>
      <a href="<?php echo esc_url(wc_get_cart_url()); ?>">Cart</a>
    </nav>
    <div><h2>Contact</h2>
      <p>Delivering across Egypt</p><a href="mailto:orders@furnilink.test">orders@furnilink.test</a>
      <p class="fine">FurniLink is a university project. Orders are recorded in WooCommerce, but no money is charged and nothing is shipped.</p>
    </div>
  </div>
</footer>
<div class="toast" role="status" aria-live="polite"></div>
<?php wp_footer(); ?>
</body>
</html>