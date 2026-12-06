document.addEventListener('DOMContentLoaded', function () {
  var mainWrap = document.querySelector('.amwaj-detail-main-img');
  var thumbsWrap = document.querySelector('.amwaj-detail-thumbs');
  if (!mainWrap) return;

  var mainImg = mainWrap.querySelector('img');
  if (!mainImg) return;

  var thumbImgs = thumbsWrap ? Array.prototype.slice.call(thumbsWrap.querySelectorAll('img')) : [];

  function fullUrl(imgEl) {
    // Prefer full-size src (avoid -150x150 or -300x300 thumbnails when enlarging)
    var s = imgEl.getAttribute('src') || imgEl.src;
    return s.replace(/-\d+x\d+(?=\.[a-zA-Z]+$)/, '');
  }

  if (thumbsWrap && thumbImgs.length) {
    var mainSrc = fullUrl(mainImg);
    var hasMainInThumbs = thumbImgs.some(function (t) { return fullUrl(t) === mainSrc; });
    if (!hasMainInThumbs) {
      var firstFig = document.createElement('figure');
      firstFig.className = 'wp-block-image size-medium';
      var clone = document.createElement('img');
      clone.src = mainImg.getAttribute('src');
      clone.alt = mainImg.alt || '';
      firstFig.appendChild(clone);
      thumbsWrap.insertBefore(firstFig, thumbsWrap.firstChild);
      thumbImgs.unshift(clone);
    }
  } else {
    thumbImgs = [mainImg];
  }

  var currentIndex = 0;

  function setActive(index) {
    if (index < 0) index = thumbImgs.length - 1;
    if (index >= thumbImgs.length) index = 0;
    currentIndex = index;

    var chosen = thumbImgs[index];
    var targetSrc = fullUrl(chosen);
    mainImg.style.opacity = '0.35';
    setTimeout(function () {
      mainImg.src = targetSrc;
      mainImg.removeAttribute('srcset');
      mainImg.style.opacity = '1';
      if (lbImg && lightbox.classList.contains('is-open')) {
        lbImg.src = targetSrc;
      }
    }, 100);

    thumbImgs.forEach(function (t, i) {
      var fig = t.closest('.wp-block-image') || t;
      if (i === index) fig.classList.add('is-active-thumb');
      else fig.classList.remove('is-active-thumb');
    });
  }

  if (thumbsWrap && thumbImgs.length > 1) {
    thumbImgs.forEach(function (t, i) {
      var fig = t.closest('.wp-block-image') || t;
      fig.style.cursor = 'pointer';
      fig.addEventListener('click', function () {
        setActive(i);
      });
    });

    var prevBtn = document.createElement('button');
    prevBtn.type = 'button';
    prevBtn.className = 'amwaj-gallery-arrow amwaj-gallery-prev';
    prevBtn.setAttribute('aria-label', 'Previous image');
    prevBtn.innerHTML = '&#8249;';
    prevBtn.addEventListener('click', function (e) { e.stopPropagation(); setActive(currentIndex - 1); });

    var nextBtn = document.createElement('button');
    nextBtn.type = 'button';
    nextBtn.className = 'amwaj-gallery-arrow amwaj-gallery-next';
    nextBtn.setAttribute('aria-label', 'Next image');
    nextBtn.innerHTML = '&#8250;';
    nextBtn.addEventListener('click', function (e) { e.stopPropagation(); setActive(currentIndex + 1); });

    mainWrap.appendChild(prevBtn);
    mainWrap.appendChild(nextBtn);
  }

  // Fullscreen Lightbox
  var lightbox = document.createElement('div');
  lightbox.className = 'amwaj-lightbox';
  lightbox.innerHTML =
    '<button type="button" class="amwaj-lb-close" aria-label="Close">&times;</button>' +
    '<button type="button" class="amwaj-lb-arrow amwaj-lb-prev" aria-label="Previous">&#8249;</button>' +
    '<img class="amwaj-lb-img" src="" alt="" />' +
    '<button type="button" class="amwaj-lb-arrow amwaj-lb-next" aria-label="Next">&#8250;</button>';
  document.body.appendChild(lightbox);

  var lbImg = lightbox.querySelector('.amwaj-lb-img');
  var lbClose = lightbox.querySelector('.amwaj-lb-close');
  var lbPrev = lightbox.querySelector('.amwaj-lb-prev');
  var lbNext = lightbox.querySelector('.amwaj-lb-next');

  if (thumbImgs.length <= 1) {
    lbPrev.style.display = 'none';
    lbNext.style.display = 'none';
  }

  function openLightbox() {
    lbImg.src = fullUrl(thumbImgs[currentIndex]);
    lbImg.alt = mainImg.alt || '';
    lightbox.classList.add('is-open');
    document.body.style.overflow = 'hidden';
  }

  function closeLightbox() {
    lightbox.classList.remove('is-open');
    document.body.style.overflow = '';
  }

  mainImg.style.cursor = 'zoom-in';
  mainImg.addEventListener('click', openLightbox);
  lbClose.addEventListener('click', closeLightbox);
  lbPrev.addEventListener('click', function (e) { e.stopPropagation(); setActive(currentIndex - 1); });
  lbNext.addEventListener('click', function (e) { e.stopPropagation(); setActive(currentIndex + 1); });
  lightbox.addEventListener('click', function (e) {
    if (e.target === lightbox) closeLightbox();
  });
  document.addEventListener('keydown', function (e) {
    if (!lightbox.classList.contains('is-open')) return;
    if (e.key === 'Escape') closeLightbox();
    if (e.key === 'ArrowLeft') setActive(currentIndex - 1);
    if (e.key === 'ArrowRight') setActive(currentIndex + 1);
  });

  if (thumbsWrap && thumbImgs.length) setActive(0);
});
