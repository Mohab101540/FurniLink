<?php get_header(); ?>
<main id="main" class="room">
  <h1 class="screen-reader-text"><?php echo FL_PLACE_LABEL; ?></h1>
  <div class="room-main">
    <div class="rooms" role="group" aria-label="Choose a room">
      <div class="room-tabs"></div>
      <label class="button alt-line small">Upload your room<input type="file" accept="image/*" class="up" hidden></label>
      <label class="button alt-line small cam-only">Take a photo<input type="file" accept="image/*" capture="environment" class="up" hidden></label>
    </div>
    <div class="stage-box"><div class="stage" tabindex="-1"><img class="bg" alt="Room preview" draggable="false"><p class="stage-hint">Choose a piece of furniture to place it here</p></div></div>
    <div class="controls" hidden>
      <div class="ctl"><button type="button" class="icon" data-do="left" aria-label="Turn left"><svg viewBox="0 0 24 24"><path d="M4 12a8 8 0 1 0 3-6.2M4 4v4.5h4.5"/></svg></button><span>Turn</span><button type="button" class="icon" data-do="right" aria-label="Turn right"><svg viewBox="0 0 24 24"><path d="M20 12a8 8 0 1 1-3-6.2M20 4v4.5h-4.5"/></svg></button></div>
      <label class="ctl size">Size <input type="range" min="50" max="200" value="100" step="1" aria-label="Size"><output>100%</output></label>
      <button type="button" class="text-link" data-do="reset">True size</button>
      <div class="dots sel-dots" role="group" aria-label="Colour"></div>
      <button type="button" class="text-link danger" data-do="remove">Remove</button>
    </div>
    <p class="room-note"></p>
    <p class="room-error" role="alert" hidden></p>
  </div>
  <aside class="room-side">
    <div class="picked" hidden>
      <h2></h2><p class="p-price"></p><p class="p-dims"></p>
      <button type="button" class="button full" data-do="add">Add to cart</button>
      <div class="row tight"><a class="text-link p-link" href="#">Back to product</a><button type="button" class="text-link" data-do="all" hidden></button><button type="button" class="text-link" data-do="save">Save picture</button></div>
    </div>
    <h2 class="pick-title">Choose furniture</h2>
    <ul class="picker"></ul>
  </aside>
</main>
<div class="toast" role="status" aria-live="polite"></div>
<?php wp_footer(); ?>
</body></html>