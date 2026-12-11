<?php
/* Product card. @version 9.4.0 */
defined('ABSPATH') || exit;
global $product;
if (!$product || !$product->is_visible()) return;
$opts = fl_options($product);
$first = $opts[0];
$url = get_permalink($product->get_id());
?>
<li <?php wc_product_class('card', $product); ?>>
  <a class="card-img" href="<?php echo esc_url($url); ?>"><?php echo $product->get_image('woocommerce_thumbnail', ['class' => 'card-photo']); ?></a>
  <div class="card-top">
    <h2><a href="<?php echo esc_url($url); ?>"><?php echo esc_html($product->get_name()); ?></a></h2>
    <span class="price"><?php echo wc_price($product->get_price(), ['decimals' => 0]); ?></span>
  </div>
  <p class="card-dims"><?php echo esc_html(fl_dims($product)); ?></p>
  <?php if (count($opts) > 1) : ?>
  <div class="dots" role="group" aria-label="Colour">
    <?php foreach ($opts as $i => $o) : ?>
      <button type="button" class="dot" style="--c:<?php echo esc_attr($o['hex']); ?>" aria-label="<?php echo esc_attr($o['label']); ?>" title="<?php echo esc_attr($o['label']); ?>" aria-pressed="<?php echo $i ? 'false' : 'true'; ?>" data-id="<?php echo $o['id']; ?>" data-img="<?php echo esc_url($o['img']); ?>"></button>
    <?php endforeach; ?>
  </div>
  <?php endif; ?>
  <div class="card-actions">
    <button type="button" class="button add" data-add="<?php echo $first['id']; ?>" data-name="<?php echo esc_attr($product->get_name()); ?>">Add to cart</button>
    <a class="text-link" href="<?php echo esc_url(fl_room_url(['item' => $product->get_sku()])); ?>" data-place><?php echo FL_PLACE_LABEL; ?></a>
    <a class="text-link quiet" href="<?php echo esc_url($url); ?>">View details</a>
  </div>
</li>