// Static content and links work without JavaScript; these add small enhancements.
const track = document.querySelector('#project-carousel');
const previous = document.querySelector('[data-direction="previous"]');
const next = document.querySelector('[data-direction="next"]');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

if (track && previous && next) {
  const carousel = track.closest('[role="region"]');
  const update = () => {
    previous.disabled = track.scrollLeft < 2;
    next.disabled = track.scrollLeft >= track.scrollWidth - track.clientWidth - 2;
    carousel.classList.toggle('cv-has-previous', !previous.disabled);
    carousel.classList.toggle('cv-at-end', next.disabled);
  };
  const advance = (direction) => {
    const card = track.firstElementChild;
    track.scrollBy({ left: direction * (card.getBoundingClientRect().width + 16), behavior: reducedMotion.matches ? 'instant' : 'smooth' });
  };
  previous.addEventListener('click', () => advance(-1));
  next.addEventListener('click', () => advance(1));
  track.addEventListener('scroll', update, { passive: true });
  new ResizeObserver(update).observe(track);
  update();
}

const navigation = [...document.querySelectorAll('.framer-1bla0rl a[href*="#"]')];
if ('IntersectionObserver' in window) {
  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      for (const link of navigation) {
        if (link.hash === `#${entry.target.id}`) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      }
    }
  }, { rootMargin: '-5% 0px -65% 0px' });
  for (const link of navigation) {
    const section = document.querySelector(link.hash);
    if (section) observer.observe(section);
  }
}
