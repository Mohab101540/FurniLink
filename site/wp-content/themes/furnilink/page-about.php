<?php get_header(); ?>
<main id="main" class="about">
  <div class="wrap intro">
    <h1>Furniture shopping that starts in your own room</h1>
    <p class="lead">FurniLink is an Egyptian online furniture store with one difference: you can see a piece standing in your room before you pay for it.</p>
  </div>
  <img class="wide" src="<?php echo fl_asset('img/hero-full.jpg'); ?>" alt="A living room furnished with FurniLink pieces">
  <div class="wrap split">
    <h2>The problem</h2>
    <div><p>A sofa is one of the largest things most people buy online, and one of the hardest to send back. A product photo can't tell you whether it will crowd the window, clash with the floor or block the door. So people hesitate, or they guess and regret it.</p></div>
    <h2>Our solution</h2>
    <div><p>We put the furniture in the room first. Pick a piece, choose <?php echo FL_PLACE_LABEL; ?>, and it appears in a photo of your space. Move it, turn it, try another colour. When it looks right, add it to your cart from the same screen.</p></div>
    <h2>Our mission</h2>
    <div><p class="big">To help everyone buy furniture with confidence, by letting them see it at home before it arrives there.</p></div>
    <h2>How the technology helps</h2>
    <div><p>Each piece is pictured from twelve angles and saved with its true width, depth and height. The visualizer uses those measurements, so a 283 cm sofa takes up more room than a 55 cm side table, and both shrink as you push them towards the back wall.</p>
    <p>In our sample rooms the scale is exact. In your own photo it is a close guide, because one picture can't tell us how far away your wall is. Check the measurements on the product page before you order.</p></div>
    <h2>Why choose FurniLink</h2>
    <div><ul class="ticks"><li>Every product can be placed in a room</li><li>Full dimensions and materials on every page</li><li>Free delivery in Egypt on orders over <?php echo fl_egp(FL_FREE_OVER); ?></li><li>Cash on delivery, InstaPay or mobile wallet</li><li>A receipt by email the moment you order</li></ul>
    <div class="row"><a class="button" href="<?php echo esc_url(wc_get_page_permalink('shop')); ?>">Shop furniture</a><a class="button alt-line" href="<?php echo esc_url(fl_room_url()); ?>"><?php echo FL_PLACE_LABEL; ?></a></div></div>
  </div>
</main>
<?php get_footer();