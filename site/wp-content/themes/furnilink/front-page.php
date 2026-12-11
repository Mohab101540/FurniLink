<?php get_header();
$shop = wc_get_page_permalink('shop'); ?>
<main id="main">
  <section class="hero">
    <div class="compare" style="--p:100%">
      <img src="<?php echo fl_asset('img/hero-full.jpg'); ?>" alt="The same room furnished with a green corner sofa, coffee table and lounge chair" fetchpriority="high">
      <img class="before" src="<?php echo fl_asset('img/hero-empty.jpg'); ?>" alt="An empty sunlit room" fetchpriority="high">
      <div class="handle" aria-hidden="true"><i></i></div>
      <input type="range" min="0" max="100" value="100" aria-label="Slide between the empty room and the furnished room">
    </div>
    <div class="hero-copy">
      <h1>See it.<br>Place it.<br>Love it.</h1>
      <p>Put any FurniLink piece in a photo of your room, at its real size, before you buy it.</p>
      <div class="row"><a class="button" href="<?php echo esc_url($shop); ?>">Shop now</a><a class="button alt" href="<?php echo esc_url(fl_room_url()); ?>"><?php echo FL_PLACE_LABEL; ?></a></div>
    </div>
  </section>

  <section class="wrap band">
    <div class="head"><h2>Start with these</h2><a class="text-link" href="<?php echo esc_url($shop); ?>">See all furniture</a></div>
    <ul class="products">
      <?php foreach (['FL-SOFA', 'FL-ARMCHAIR', 'FL-SIDEBOARD', 'FL-DINING'] as $sku) {
          $post = get_post(wc_get_product_id_by_sku($sku)); if (!$post) continue;
          setup_postdata($GLOBALS['post'] = $post); wc_get_template_part('content', 'product');
      } wp_reset_postdata(); ?>
    </ul>
  </section>

  <section class="how">
    <div class="wrap">
      <a class="how-shot" href="<?php echo esc_url(fl_room_url()); ?>"><img src="<?php echo fl_asset('img/how.jpg'); ?>" alt="The room visualizer with a cognac armchair placed in a green room" loading="lazy"></a>
      <div>
        <h2>Will it fit? Look and see.</h2>
        <ol class="steps">
          <li><strong>Choose a room</strong>Upload a photo of yours, or start with one of our three.</li>
          <li><strong>Place the furniture</strong>Drag it, turn it and change its colour. It gets smaller as it moves away from you.</li>
          <li><strong>Add it to your cart</strong>Buy the piece you just placed without leaving the room.</li>
        </ol>
        <a class="button" href="<?php echo esc_url(fl_room_url()); ?>">Try it in a room</a>
      </div>
    </div>
  </section>

  <section class="wrap band">
    <h2>Shop by category</h2>
    <div class="cats">
      <?php foreach (['seating' => ['Seating', 'life-sofa.jpg'], 'tables' => ['Tables', 'life-dining.jpg'], 'storage' => ['Storage', 'life-shelf.jpg']] as $slug => [$name, $img]) {
          $link = get_term_link($slug, 'product_cat'); if (is_wp_error($link)) continue; ?>
        <a href="<?php echo esc_url($link); ?>"><img src="<?php echo fl_asset("img/$img"); ?>" alt="" loading="lazy"><span><?php echo $name; ?></span></a>
      <?php } ?>
    </div>
  </section>

  <section class="wrap band why">
    <h2>Why people choose FurniLink</h2>
    <dl>
      <div><dt>You see it before you pay</dt><dd>Every piece we sell can be placed in a room. No guessing from a white background.</dd></div>
      <div><dt>The measurements are real</dt><dd>Width, depth and height are on every product, and the visualizer uses the same numbers.</dd></div>
      <div><dt>Your photo stays with you</dt><dd>Room photos open in your browser. They are never sent to us.</dd></div>
      <div><dt>Delivery is simple</dt><dd><?php echo fl_egp(FL_DELIVERY); ?> to any governorate, and free when your order passes <?php echo fl_egp(FL_FREE_OVER); ?>.</dd></div>
      <div><dt>Pay the way you like</dt><dd>Cash on delivery, InstaPay or a mobile wallet such as Vodafone Cash.</dd></div>
      <div><dt>Made for Egypt</dt><dd>Prices in Egyptian pounds, with delivery to every governorate.</dd></div>
    </dl>
  </section>

  <section class="closing">
    <img src="<?php echo fl_asset('img/life-sideboard.jpg'); ?>" alt="A slatted walnut sideboard against a green wall" loading="lazy">
    <div class="wrap"><h2>Your room is the showroom.</h2><a class="button light" href="<?php echo esc_url($shop); ?>">Shop now</a></div>
  </section>
</main>
<?php get_footer();