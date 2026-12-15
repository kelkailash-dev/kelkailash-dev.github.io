/* Simon Kwan & Associates — site behaviour
   Data comes from js/data.js (generated from content/*.json) */
(function () {
  'use strict';
  var DATA = window.SKA_DATA || { slides: [], projects: [], awards: [] };

  /* ------------------------------------------------- slideshow */
  var slides = DATA.slides || [];
  if (slides.length) {
    var holder = document.getElementById('slideshow');
    if (holder) {
      var titles = DATA.slideTitles || {};
      slides.forEach(function (file, i) {
        var a = document.createElement('a');
        a.className = 'slide' + (i === 0 ? ' active' : '');
        a.href = '/projects/';
        a.setAttribute('aria-label', 'View projects');
        var img = document.createElement('img');
        img.src = file;
        if (i > 2) img.loading = 'lazy';
        img.alt = '';
        a.appendChild(img);
        var t = titles[file];
        if (t) {
          var sp = document.createElement('span');
          sp.className = 'slide-title';
          sp.textContent = t.replace(/\u200b/g, '');
          a.appendChild(sp);
        }
        holder.appendChild(a);
      });

      var nodes = Array.prototype.slice.call(holder.querySelectorAll('.slide'));
      var counter = document.getElementById('slide-counter');
      var cur = 0;
      var timer = null;
      var INTERVAL = 6500;

      function show(i) {
        cur = (i + nodes.length) % nodes.length;
        nodes.forEach(function (n, j) { n.classList.toggle('active', j === cur); });
        if (counter) counter.textContent = (cur + 1) + '/' + nodes.length;
      }
      function restart() {
        if (timer) clearInterval(timer);
        timer = setInterval(function () { show(cur + 1); }, INTERVAL);
      }

      var prev = document.getElementById('slide-prev');
      var next = document.getElementById('slide-next');
      if (prev) prev.addEventListener('click', function (e) { e.preventDefault(); show(cur - 1); restart(); });
      if (next) next.addEventListener('click', function (e) { e.preventDefault(); show(cur + 1); restart(); });

      document.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight') { show(cur + 1); restart(); }
        if (e.key === 'ArrowLeft') { show(cur - 1); restart(); }
      });

      // pause while the tab is hidden
      document.addEventListener('visibilitychange', function () {
        if (document.hidden) { if (timer) clearInterval(timer); }
        else restart();
      });

      show(0);
      restart();
    }
  }

  /* ------------------------------------------------- projects marquee rows
     Each category row loops horizontally like a conveyor belt.
     Rows alternate direction and get different speeds for variety.
     Hovering a row pauses it so photos can be clicked. */
  var ROW_H = 250;
  var SPEEDS = [42, 58, 36, 66, 48, 54];   // seconds per loop, per row
  var rows = Array.prototype.slice.call(document.querySelectorAll('.grow[data-marquee]'));
  rows.forEach(function (grow, idx) {
    var track = grow.querySelector('.track');
    if (!track) return;

    // size each cell from its native aspect ratio once known
    function sizeCell(cell) {
      var img = cell.querySelector('img');
      var w = parseInt(cell.dataset.w, 10) || 0;
      var h = parseInt(cell.dataset.h, 10) || 0;
      if ((!w || !h) && img && img.naturalWidth) { w = img.naturalWidth; h = img.naturalHeight; }
      if (w && h) cell.style.width = Math.round(ROW_H * w / h) + 'px';
    }
    Array.prototype.slice.call(track.querySelectorAll('.cell')).forEach(function (cell) {
      var img = cell.querySelector('img');
      sizeCell(cell);
      if (img && !img.complete) img.addEventListener('load', function () { sizeCell(cell); });
    });

    // duplicate the cells INSIDE the animated track so translateX(-50%)
    // loops seamlessly (two identical copies side by side)
    var originals = Array.prototype.slice.call(track.querySelectorAll('.cell'));
    originals.forEach(function (c) {
      var dup = c.cloneNode(true);
      dup.removeAttribute('tabindex');
      dup.setAttribute('aria-hidden', 'true');
      dup.querySelectorAll('img').forEach(function (i) { i.loading = 'lazy'; });
      track.appendChild(dup);
    });

    // direction + speed variety: even rows drift left, odd rows drift right
    var dirLeft = (idx % 2 === 0);
    track.style.setProperty('--dur', SPEEDS[idx % SPEEDS.length] + 's');
    if (!dirLeft) track.style.animationDirection = 'reverse';
  });

  /* ------------------------------------------------- projects lightbox */
  var cells = Array.prototype.slice.call(document.querySelectorAll('.grow .cell:not(.clone .cell)'))
    .filter(function (c) { return !c.closest('.clone'); });
  if (cells.length) {
    var lb = document.getElementById('lightbox');
    var lbImg = lb && lb.querySelector('.lb-img-wrap img');
    var lbTitle = lb && lb.querySelector('.lb-title');
    var lbDesc = lb && lb.querySelector('.lb-desc');
    var lbCount = lb && lb.querySelector('.lb-count');
    if (lb && lbImg) {
      var data = cells.map(function (c) { return c._data; });
      var idx = 0;

      function splitBilingual(text) {
        if (!text) return { zh: '', en: '' };
        // Wix titles/descriptions: Chinese lines first, then English, separated by \n\n or \n
        var t = text.replace(/\u200b/g, '');
        var parts = t.split(/\n\n+/);
        if (parts.length >= 2) {
          return { zh: parts[0].trim(), en: parts.slice(1).join(' ').trim() };
        }
        var lines = t.split('\n');
        var zh = [], en = [];
        lines.forEach(function (ln) {
          if (/[\u4e00-\u9fff]/.test(ln)) zh.push(ln); else en.push(ln);
        });
        return { zh: zh.join(' · '), en: en.join(' ') };
      }

      function render() {
        var d = data[idx];
        if (!d) return;
        lbImg.src = d.file;
        lbImg.alt = d.title || '';
        var b = splitBilingual(d.title);
        lbTitle.innerHTML =
          '<span class="zh"></span><span class="en"></span>';
        lbTitle.querySelector('.zh').textContent = b.zh;
        lbTitle.querySelector('.en').textContent = b.en;
        // render description exactly as the Wix original: plain
        // left-justified text with inline "•" separators; the © copyright
        // line stays pinned as a footer at the bottom
        var raw = d.description ? d.description.replace(/\u200b/g, '') : '';
        var cIdx = raw.indexOf('©');
        lbDesc.textContent = '';
        var bodySpan = document.createElement('span');
        bodySpan.style.whiteSpace = 'pre-line';
        bodySpan.textContent = cIdx > -1 ? raw.slice(0, cIdx).replace(/\s+$/, '') : raw;
        lbDesc.appendChild(bodySpan);
        if (cIdx > -1) {
          var copySpan = document.createElement('span');
          copySpan.className = 'lb-copy';
          copySpan.textContent = raw.slice(cIdx);
          lbDesc.appendChild(copySpan);
        }
        lbCount.textContent = (idx + 1) + ' / ' + data.length;
      }
      function open(i) {
        idx = i; render();
        lb.classList.add('open');
        document.body.style.overflow = 'hidden';
      }
      function close() {
        lb.classList.remove('open');
        document.body.style.overflow = '';
      }

      cells.forEach(function (c, i) {
        c.addEventListener('click', function () { open(i); });
        c.addEventListener('keydown', function (e) {
          if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(i); }
        });
      });

      lb.querySelector('.lb-close').addEventListener('click', close);
      lb.querySelector('.lb-arrow.prev').addEventListener('click', function () { idx = (idx - 1 + data.length) % data.length; render(); });
      lb.querySelector('.lb-arrow.next').addEventListener('click', function () { idx = (idx + 1) % data.length; render(); });
      lb.addEventListener('click', function (e) { if (e.target === lb) close(); });

      document.addEventListener('keydown', function (e) {
        if (!lb.classList.contains('open')) return;
        if (e.key === 'Escape') close();
        if (e.key === 'ArrowRight') { idx = (idx + 1) % data.length; render(); }
        if (e.key === 'ArrowLeft') { idx = (idx - 1 + data.length) % data.length; render(); }
      });

      // deep links: /projects/#project=12 opens the lightbox on that project
      var m = (location.hash || '').match(/project=(\d+)/);
      if (m && m[1] >= 1 && m[1] <= data.length) open(m[1] - 1);
    }
  }

})();
