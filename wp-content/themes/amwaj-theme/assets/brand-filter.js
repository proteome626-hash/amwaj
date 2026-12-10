document.addEventListener('DOMContentLoaded', function () {
  // 1. Dynamic Hero Showcase Slider
  var slider = document.querySelector('.amwaj-hero-slider');
  if (slider) {
    var slides = Array.prototype.slice.call(slider.querySelectorAll('.wp-block-image'));
    if (slides.length > 1) {
      var cur = 0;
      var dotsWrap = document.createElement('div');
      dotsWrap.className = 'amwaj-hero-dots';
      var dots = slides.map(function (_, idx) {
        var btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'amwaj-hero-dot' + (idx === 0 ? ' is-active' : '');
        btn.setAttribute('aria-label', 'Slide ' + (idx + 1));
        btn.addEventListener('click', function () { goSlide(idx); restartTimer(); });
        dotsWrap.appendChild(btn);
        return btn;
      });
      slider.appendChild(dotsWrap);

      function goSlide(i) {
        slides[cur].classList.remove('is-active');
        dots[cur].classList.remove('is-active');
        cur = (i + slides.length) % slides.length;
        slides[cur].classList.add('is-active');
        dots[cur].classList.add('is-active');
      }

      slides[0].classList.add('is-active');
      var timer = setInterval(function () { goSlide(cur + 1); }, 4200);
      function restartTimer() {
        clearInterval(timer);
        timer = setInterval(function () { goSlide(cur + 1); }, 4200);
      }
      slider.addEventListener('mouseenter', function () { clearInterval(timer); });
      slider.addEventListener('mouseleave', restartTimer);
    } else if (slides.length === 1) {
      slides[0].classList.add('is-active');
    }
  }

  // 2. Interactive Care Line Filter
  var filterRoot = document.querySelector('.amwaj-filter-bar-wrap');
  var rangeSections = Array.prototype.slice.call(document.querySelectorAll('.amwaj-range-section'));
  if (filterRoot && rangeSections.length) {
    var toggleBtn = filterRoot.querySelector('.amwaj-filter-toggle-btn');
    var panel = filterRoot.querySelector('.amwaj-filter-panel');
    var chips = Array.prototype.slice.call(filterRoot.querySelectorAll('.amwaj-filter-chip'));

    if (toggleBtn && panel) {
      toggleBtn.addEventListener('click', function () {
        panel.classList.toggle('is-collapsed');
        var expanded = !panel.classList.contains('is-collapsed');
        toggleBtn.setAttribute('aria-expanded', expanded ? 'true' : 'false');
      });
    }

    function applyFilter(targetRange) {
      chips.forEach(function (c) {
        if (c.getAttribute('data-filter') === targetRange) c.classList.add('is-active');
        else c.classList.remove('is-active');
      });
      rangeSections.forEach(function (sec) {
        if (targetRange === 'all' || sec.getAttribute('data-range') === targetRange) {
          sec.style.display = '';
          sec.classList.add('is-visible');
        } else {
          sec.style.display = 'none';
        }
      });
    }

    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        var val = chip.getAttribute('data-filter');
        applyFilter(val);
        if (val !== 'all') {
          var targetSec = document.querySelector('.amwaj-range-section[data-range="' + val + '"]');
          if (targetSec) {
            targetSec.scrollIntoView({ behavior: 'smooth', block: 'start' });
          }
        }
      });
    });

    var heroFilterJump = document.querySelector('a[href="#care-lines-filter"]');
    if (heroFilterJump && panel) {
      heroFilterJump.addEventListener('click', function () {
        panel.classList.remove('is-collapsed');
      });
    }
  }

  // 3. Scroll Reveal Animations
  var reveals = Array.prototype.slice.call(document.querySelectorAll('.amwaj-reveal'));
  if (reveals.length && 'IntersectionObserver' in window) {
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          obs.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08 });
    reveals.forEach(function (el) { obs.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('is-visible'); });
  }

  // 4. Clean Mobile Navigation Drawer
  var header = document.querySelector('.amwaj-header-glass');
  var nav = header ? header.querySelector('.wp-block-navigation') : null;
  var headerRow = header ? header.querySelector('.alignwide') : null;
  if (header && nav && headerRow) {
    var links = Array.prototype.slice.call(nav.querySelectorAll('a.wp-block-navigation-item__content, ul a'));
    if (links.length) {
      var menuBtn = document.createElement('button');
      menuBtn.type = 'button';
      menuBtn.className = 'amwaj-mobile-menu-btn';
      menuBtn.setAttribute('aria-label', 'Toggle menu');
      menuBtn.setAttribute('aria-expanded', 'false');
      menuBtn.innerHTML = '&#9776;';
      headerRow.appendChild(menuBtn);

      var drawer = document.createElement('nav');
      drawer.className = 'amwaj-mobile-drawer';
      drawer.setAttribute('aria-label', 'Mobile navigation');
      links.forEach(function (a) {
        var item = document.createElement('a');
        item.href = a.getAttribute('href');
        item.textContent = a.textContent.trim();
        item.addEventListener('click', function () {
          drawer.classList.remove('is-open');
          menuBtn.innerHTML = '&#9776;';
          menuBtn.setAttribute('aria-expanded', 'false');
        });
        drawer.appendChild(item);
      });
      header.appendChild(drawer);

      menuBtn.addEventListener('click', function () {
        var open = drawer.classList.toggle('is-open');
        menuBtn.innerHTML = open ? '&times;' : '&#9776;';
        menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      });
    }
  }
});
