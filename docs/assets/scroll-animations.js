/*
Bradley Quant scroll animations.

Unlike the common IntersectionObserver pattern (observe once, unobserve
after the element first appears), every element here is watched forever:
scrolling an element OUT of view resets it back to its hidden state, so
scrolling it back INTO view plays the animation again from the start.
This applies to every page that includes this script.

Classes used:
  .bq-scroll-fade   -- plain body text: fades and slides up
  .bq-scroll-border -- gallery images: fades and slides up (never side-slide,
                        and never applied to the banner -- banners and
                        images in general never move on this site, this is
                        a one-time reveal, not continuous motion)
  .bq-feature-card  -- the 6 homepage cards: card fades/slides up first,
                        then its paragraph text fades in after, same
                        duration as the card itself
  .bq-scroll-heading -- section headings: a gold underline draws in,
                         matching the nav bar's own underline style
  .bq-scroll-list    -- a <ul>/<ol> whose items stagger in one after
                         another, each with the same fade duration as
                         body text
*/
(function () {
  function makeObserver(className, options) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        entry.target.classList.toggle('bq-inview', entry.isIntersecting);
      });
    }, options || { threshold: 0.15 });
    document.querySelectorAll('.' + className).forEach((el) => observer.observe(el));
  }

  function makeListObserver() {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        const items = entry.target.querySelectorAll('li');
        if (entry.isIntersecting) {
          items.forEach((li, i) => { li.style.transitionDelay = (i * 0.12) + 's'; });
          entry.target.classList.add('bq-inview');
        } else {
          entry.target.classList.remove('bq-inview');
          items.forEach((li) => { li.style.transitionDelay = '0s'; });
        }
      });
    }, { threshold: 0.15 });
    document.querySelectorAll('.bq-scroll-list').forEach((el) => observer.observe(el));
  }

  function tagCodeBlocks() {
    document.querySelectorAll('.page-content pre').forEach((el) => {
      el.classList.add('bq-scroll-fade');
    });
  }

  function setupFooterReveal() {
    const stack = document.querySelector('.footer-logo-stack');
    if (!stack) return;
    // Click toggles the Analytics logo hidden/shown. If already revealed
    // and the click lands on the Analytics logo itself, let it navigate
    // normally instead of toggling. Hover still reveals it on desktop via
    // CSS alone; this is the click/tap equivalent for touch devices,
    // which have no hover state at all.
    stack.addEventListener('click', (e) => {
      const isRevealed = stack.classList.contains('bq-revealed');
      if (!isRevealed) {
        e.preventDefault();
        stack.classList.add('bq-revealed');
      } else if (!e.target.closest('.footer-analytics-link')) {
        e.preventDefault();
        stack.classList.remove('bq-revealed');
      }
    });
    // Scrolling the stack out of view and back resets it to hidden,
    // requiring a fresh hover or click to reveal again each time.
    const footerObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) stack.classList.remove('bq-revealed');
      });
    }, { threshold: 0 });
    footerObserver.observe(stack);
  }

  function resetAndReplayAnimations() {
    // Forces each element's pre-animation inline style directly rather
    // than only removing .bq-inview and hoping the resulting CSS
    // transition fires -- confirmed through direct testing (on the
    // Analytics side, this script's counterpart) that the class-only
    // approach never actually replayed anything visibly, seemingly
    // because the browser coalesces the remove-then-re-add into a
    // single style recalculation with no net change to animate.
    const managed = document.querySelectorAll('.bq-scroll-fade, .bq-scroll-border, .bq-feature-card, .bq-scroll-list');
    const restoreList = [];
    managed.forEach((el) => {
      const cs = getComputedStyle(el);
      restoreList.push({ el, opacity: cs.opacity, transform: cs.transform });
      el.classList.remove('bq-inview');
      el.style.transition = 'none';
      el.style.opacity = '0';
      el.style.transform = (cs.transform && cs.transform !== 'none') ? 'translateY(14px)' : '';
    });
    // Headings animate their underline via a ::after pseudo-element,
    // which has no JS-accessible style object of its own -- forced back
    // to 0 width through the dedicated .bq-force-reset class instead
    // (see site.css) rather than the inline-style approach above.
    const headings = document.querySelectorAll('.bq-scroll-heading');
    headings.forEach((el) => {
      el.classList.remove('bq-inview');
      el.classList.add('bq-force-reset');
    });
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        restoreList.forEach(({ el }) => {
          el.style.transition = '';
          el.style.opacity = '';
          el.style.transform = '';
        });
        headings.forEach((el) => el.classList.remove('bq-force-reset'));
        makeObserver('bq-scroll-fade');
        makeObserver('bq-scroll-border');
        makeObserver('bq-feature-card');
        makeObserver('bq-scroll-heading');
        makeListObserver();
      });
    });
  }

  function init() {
    tagCodeBlocks();
    setupFooterReveal();
    makeObserver('bq-scroll-fade');
    makeObserver('bq-scroll-border');
    makeObserver('bq-feature-card');
    makeObserver('bq-scroll-heading');
    makeListObserver();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  // pageshow fires on every page view, including a fresh load -- but
  // critically, ALSO when the browser restores a page from its
  // back-forward cache (clicking Back/Forward to a page you already
  // visited), which normally skips re-running any of the above load
  // logic entirely and just repaints the page exactly as it was left,
  // already fully faded in. event.persisted is true specifically for
  // that restored-from-cache case, which is what this checks for
  // before replaying everything from scratch.
  // pageshow fires on every page view. Originally this only reacted
  // when event.persisted was true (a real bfcache restore, which
  // skips the normal load sequence and shows the page exactly as it
  // was left, already fully faded in). Direct testing with a real
  // browser back-navigation surfaced a case where the page came back
  // already fully visible despite persisted being reported as false
  // -- rather than depend on correctly detecting which case is
  // happening, this now resets and replays unconditionally on every
  // pageshow. That's harmless on a genuinely fresh first load (nothing
  // has .bq-inview yet at that point, so there's nothing to reset),
  // and correctly handles every other case without needing to know
  // which navigation mechanism actually occurred.
  window.addEventListener('pageshow', () => {
    resetAndReplayAnimations();
  });
})();
