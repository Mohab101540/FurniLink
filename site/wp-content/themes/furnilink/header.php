<!doctype html>
<html <?php language_attributes(); ?>>
<head>
<meta charset="<?php bloginfo('charset'); ?>">
<meta name="viewport" content="width=device-width, initial-scale=1">
<?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap">
    <a class="logo" href="<?php echo esc_url(home_url('/')); ?>" aria-label="FurniLink home"><?php echo fl_logo(); ?></a>
    <button class="menu-btn" aria-expanded="false" aria-controls="nav">Menu</button>
    <nav id="nav" class="nav" aria-label="Main">
      <?php
      $links = ['Home' => home_url('/'), 'Shop' => wc_get_page_permalink('shop'), FL_PLACE_LABEL => fl_room_url(), 'About' => home_url('/about/')];
      foreach ($links as $label => $url) {
          $on = ($label === 'Home' && is_front_page()) || ($label === 'Shop' && (is_woocommerce())) || ($label === FL_PLACE_LABEL && is_page('room')) || ($label === 'About' && is_page('about'));
          echo '<a href="' . esc_url($url) . '"' . ($on ? ' aria-current="page"' : '') . '>' . esc_html($label) . '</a>';
      }
      ?>
    </nav>
    <a class="cart-link" href="<?php echo esc_url(wc_get_cart_url()); ?>">Cart <?php echo fl_cart_count(); ?></a>
  </div>
</header>