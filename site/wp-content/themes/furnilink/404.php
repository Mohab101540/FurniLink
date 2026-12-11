<?php get_header(); ?>
<main id="main" class="wrap page empty-state">
  <h1>We can't find that page</h1>
  <p>The address may have changed. The furniture is still here.</p>
  <a class="button" href="<?php echo esc_url(wc_get_page_permalink('shop')); ?>">Browse furniture</a>
</main>
<?php get_footer();