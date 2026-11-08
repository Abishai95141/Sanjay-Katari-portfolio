/* Row-by-row reveal for the card grids added for this portfolio
 * (farm tiles, group companies). The template's [cards-anim] staggers every
 * child by 0.2s, which drags on grids of six to twelve cards. */
(function () {
  function start() {
    if (!window.gsap || !window.ScrollTrigger) return setTimeout(start, 50);
    var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    document.querySelectorAll('[data-k-reveal]').forEach(function (grid) {
      var items = Array.prototype.slice.call(grid.children);
      if (reduce) return;
      gsap.set(items, { opacity: 0, y: 40 });
      ScrollTrigger.batch(items, {
        start: 'top 88%',
        once: true,
        onEnter: function (batch) {
          gsap.to(batch, { opacity: 1, y: 0, duration: 0.7, stagger: 0.08, ease: 'power2.out' });
        }
      });
    });
  }
  start();
})();
