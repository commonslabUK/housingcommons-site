/* Stroud Housing Commons: the buying-plan chart, and page-to-page navigation when the
   site is shown inside another page's frame (a shared preview). On its own domain the
   links are ordinary links and only the chart code runs. */
(function () {
  'use strict';

  /* Homes owned at the end of each plan year, 1 to 50. Source: working model as read
     for the Board briefing, 10 November 2026 (continuing-purchase case). */
  var PACE = {
    plan: [1,2,4,7,11,13,16,19,21,24,28,31,33,36,39,42,46,51,57,63,70,78,86,94,102,110,118,126,134,142,150,158,166,174,182,190,198,206,214,222,230,238,246,254,262,270,278,286,294,302],
    c16: [1,2,4,7,11,13,16,19,21,24,28,31,33,39,45,52,60,69,80,93,107,122,138,154,170,186,202,218,234,250,266,282,298,314,330,346,362,378,394,410,426,442,458,474,490,506,522,538,554,570],
    c40: [1,2,4,7,11,13,16,19,21,24,28,31,33,42,51,62,75,93,117,147,182,219,258,297,337,377,417,457,497,537,577,617,657,697,737,777,817,857,897,937,977,1017,1057,1097,1137,1177,1217,1257,1297,1337]
  };
  var SERIES = [
    { key: 'plan', name: 'The plan: up to 8 a year', color: 'var(--s1)' },
    { key: 'c16', name: 'Tested: up to 16 a year', color: 'var(--s2)' },
    { key: 'c40', name: 'Tested: up to 40 a year', color: 'var(--s3)' }
  ];
  var NS = 'http://www.w3.org/2000/svg';
  var fmt = function (v) { return Math.round(v).toLocaleString('en-GB'); };

  function el(name, attrs, text) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  }

  function tipEl() {
    var t = document.getElementById('tip');
    if (!t) { t = document.createElement('div'); t.id = 'tip'; t.hidden = true; document.body.appendChild(t); }
    return t;
  }
  function showTip(e, html) {
    var t = tipEl(), p = e.touches ? e.touches[0] : e;
    t.innerHTML = html; t.hidden = false;
    var r = t.getBoundingClientRect(), x = p.clientX + 14, y = p.clientY + 14;
    if (x + r.width > innerWidth - 8) x = p.clientX - r.width - 14;
    if (x < 8) x = 8;
    if (y + r.height > innerHeight - 8) y = p.clientY - r.height - 14;
    t.style.left = x + 'px'; t.style.top = y + 'px';
  }
  function hideTip() { var t = document.getElementById('tip'); if (t) t.hidden = true; }

  function drawPace() {
    var host = document.getElementById('pace-chart');
    if (!host) return;
    host.querySelectorAll('svg').forEach(function (s) { s.remove(); });
    /* Series names come from the legend above the chart, so the page's words stay in one place. */
    var legend = host.parentNode.querySelectorAll('.legend li');
    SERIES.forEach(function (s, i) { if (legend[i] && legend[i].textContent.trim()) s.name = legend[i].textContent.trim(); });
    var w = Math.max(280, host.clientWidth), h = 320;
    var m = { l: 46, r: 52, t: 14, b: 30 }, pw = w - m.l - m.r, ph = h - m.t - m.b;
    var n = 50, ymax = 1400;
    var X = function (i) { return m.l + pw * i / (n - 1); };
    var Y = function (v) { return m.t + ph * (1 - v / ymax); };
    var svg = el('svg', { viewBox: '0 0 ' + w + ' ' + h, height: h, role: 'img',
      'aria-label': host.getAttribute('data-label') || 'Line chart of homes owned at three buying paces.' });
    host.appendChild(svg);

    for (var v = 0; v <= ymax; v += 200) {
      svg.appendChild(el('line', { x1: m.l, x2: w - m.r, y1: Y(v), y2: Y(v), stroke: v ? 'var(--line)' : 'var(--muted)', 'stroke-width': 1 }));
      svg.appendChild(el('text', { x: m.l - 8, y: Y(v) + 4, 'text-anchor': 'end', 'font-size': 12.5, fill: 'var(--muted)' }, fmt(v)));
    }
    [1, 10, 20, 30, 40, 50].forEach(function (yr, k) {
      svg.appendChild(el('text', { x: X(yr - 1), y: h - 8, 'text-anchor': 'middle', 'font-size': 12.5, fill: 'var(--muted)' }, (k ? '' : 'Year ') + yr));
    });

    SERIES.forEach(function (s) {
      var d = '';
      PACE[s.key].forEach(function (val, i) { d += (i ? 'L' : 'M') + X(i).toFixed(1) + ',' + Y(val).toFixed(1); });
      svg.appendChild(el('path', { d: d, fill: 'none', stroke: s.color, 'stroke-width': 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }));
      var last = PACE[s.key][n - 1];
      svg.appendChild(el('circle', { cx: X(n - 1), cy: Y(last), r: 4.5, fill: s.color, stroke: 'var(--surface)', 'stroke-width': 2 }));
      svg.appendChild(el('text', { x: X(n - 1) + 9, y: Y(last) + 4, 'font-size': 13, 'font-weight': 700, fill: 'var(--ink)' }, fmt(last)));
    });

    var cross = svg.appendChild(el('line', { y1: m.t, y2: m.t + ph, stroke: 'var(--muted)', 'stroke-width': 1, visibility: 'hidden' }));
    var hit = svg.appendChild(el('rect', { x: m.l, y: m.t, width: pw, height: ph, fill: 'transparent' }));
    function move(e) {
      var r = svg.getBoundingClientRect(), p = e.touches ? e.touches[0] : e;
      var i = Math.round((p.clientX - r.left - m.l) / pw * (n - 1));
      i = Math.max(0, Math.min(n - 1, i));
      cross.setAttribute('x1', X(i)); cross.setAttribute('x2', X(i)); cross.setAttribute('visibility', 'visible');
      showTip(e, '<b>Year ' + (i + 1) + '</b><br>' + SERIES.map(function (s) {
        return '<i style="background:' + s.color + '"></i>' + s.name + ': ' + fmt(PACE[s.key][i]) + ' homes';
      }).join('<br>'));
    }
    function off() { cross.setAttribute('visibility', 'hidden'); hideTip(); }
    hit.addEventListener('mousemove', move);
    hit.addEventListener('touchstart', move, { passive: true });
    hit.addEventListener('touchmove', move, { passive: true });
    hit.addEventListener('mouseleave', off);
    hit.addEventListener('touchend', off);
  }

  function initFilm() {
    var player = document.querySelector('.film-player');
    if (!player) return;
    var video = player.querySelector('video');
    var start = player.querySelector('.film-start');
    if (!video || !start) return;
    function nativeControls() {
      start.hidden = true;
      video.controls = true;
    }
    start.hidden = false;
    video.controls = false;
    start.addEventListener('click', function () {
      nativeControls();
      video.focus({ preventScroll: true });
      video.play().catch(nativeControls);
    });
    video.addEventListener('play', nativeControls);
    video.addEventListener('error', nativeControls);
  }

  /* The model street film is a page of its own. Pressing its picture loads it into the
     player and starts it. Without this script the picture is a plain link to the film. */
  document.addEventListener('click', function (e) {
    var link = e.target.closest ? e.target.closest('a[data-film]') : null;
    if (!link || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    var frame = document.createElement('iframe');
    frame.src = link.getAttribute('data-film');
    frame.title = link.getAttribute('data-title') || '';
    frame.setAttribute('allow', 'fullscreen');
    frame.setAttribute('allowfullscreen', '');
    link.parentNode.classList.add('is-playing');
    link.parentNode.replaceChild(frame, link);
    frame.focus();
  });

  /* The light and dark switch. The site opens light; the choice is kept on this device. */
  var root = document.documentElement;
  function syncTheme() {
    var dark = root.getAttribute('data-theme') === 'dark';
    document.querySelectorAll('.theme-btn').forEach(function (b) {
      var label = b.getAttribute(dark ? 'data-light' : 'data-dark');
      b.setAttribute('aria-pressed', dark ? 'true' : 'false');
      b.setAttribute('aria-label', label); b.title = label;
    });
  }
  function toggleTheme() {
    var dark = root.getAttribute('data-theme') !== 'dark';
    if (dark) root.setAttribute('data-theme', 'dark'); else root.removeAttribute('data-theme');
    try { localStorage.setItem('shc-theme', dark ? 'dark' : 'light'); } catch (e) { /* not kept, still works */ }
    syncTheme();
  }

  /* Review mode: a page opened with ?review (or ?review=GROUP, the id of a Hypothesis group)
     loads the Hypothesis comment panel. The address is the only switch: nothing is stored, and
     visitors using the ordinary address never contact Hypothesis. Links between pages carry it on. */
  function initReview() {
    var note = document.querySelector('.review-note');
    var ask = /[?&]review(?:=([A-Za-z0-9_-]*))?(?=&|$)/.exec(location.search);
    if (!note || !ask) return;
    var group = ask[1] || '', query = '?review' + (group ? '=' + group : '');
    note.hidden = false;
    document.querySelectorAll('a[href]').forEach(function (a) {
      var m = /^([a-z-]+\.html)(#[\w-]+)?$/.exec(a.getAttribute('href'));
      if (m) a.setAttribute('href', m[1] + query + (m[2] || ''));
    });
    note.querySelector('.review-leave').setAttribute('href', location.pathname);

    /* One address for each page, so comments stay together however the page was opened. */
    var canonical = document.createElement('link');
    canonical.rel = 'canonical';
    canonical.href = location.origin + location.pathname.replace(/index\.html$/, '');
    document.head.appendChild(canonical);

    /* With a group in the address, the panel offers that group and not Public. On a wide
       screen the page moves over to make room for the panel; on a narrow one it opens on a tap. */
    var wide = window.innerWidth >= 1000;
    window.hypothesisConfig = function () {
      var config = {
        openSidebar: wide,
        sideBySide: { mode: 'manual', isActive: function () { return wide; } },
        onLayoutChange: function (state) {
          var room = state.expanded && window.innerWidth - state.width >= 560;
          document.documentElement.classList.toggle('panel-open', room);
          document.documentElement.style.setProperty('--panel', state.width + 'px');
          drawPace();
        }
      };
      if (group) config.groupsAllowlist = [group];
      return config;
    };
    if (group) {
      /* Hypothesis ignores `group` in the function above; it reads it only from a block like this. */
      var settings = document.createElement('script');
      settings.type = 'application/json';
      settings.className = 'js-hypothesis-config';
      settings.textContent = JSON.stringify({ group: group });
      document.head.appendChild(settings);
    }
    var panel = document.createElement('script');
    panel.async = true;
    panel.src = 'https://hypothes.is/embed.js';
    document.head.appendChild(panel);
  }

  function init() { drawPace(); initFilm(); syncTheme(); }
  init();
  initReview();
  var timer;
  addEventListener('resize', function () { clearTimeout(timer); timer = setTimeout(drawPace, 150); });
  addEventListener('scroll', hideTip, { passive: true });

  /* The menu button on small screens, and the copy buttons on the press page. */
  document.addEventListener('click', function (e) {
    var t = e.target.closest ? e.target.closest('.menu-btn, .copy, .theme-btn') : null;
    if (!t) return;
    if (t.classList.contains('theme-btn')) { toggleTheme(); return; }
    if (t.classList.contains('menu-btn')) {
      var nav = document.getElementById('site-nav');
      var open = nav.classList.toggle('open');
      t.setAttribute('aria-expanded', open ? 'true' : 'false');
      return;
    }
    var src = document.getElementById(t.getAttribute('data-copy'));
    if (!src || !navigator.clipboard) return;
    navigator.clipboard.writeText(src.textContent.trim()).then(function () {
      var was = t.textContent; t.textContent = 'Copied';
      setTimeout(function () { t.textContent = was; }, 1800);
    }).catch(function () { t.textContent = 'Select the text to copy it'; });
  });

  /* Framed previews: a page shown inside a sandboxed frame may not be allowed to follow
     links to its sibling pages, so load them into this document instead and keep the
     page name in the address hash. */
  var framed;
  try { framed = window.self !== window.top; } catch (e) { framed = true; }
  if (!framed) return;

  var PAGES = ['index', 'how-it-works', 'finance', 'model', 'tenants', 'support', 'press', 'about', 'legal'];
  var here = document.body.getAttribute('data-page') || 'index';

  function scrollToId(id) {
    var t = id && document.getElementById(id);
    if (t) t.scrollIntoView(); else window.scrollTo(0, 0);
  }

  function load(name, anchor, setHash) {
    return fetch(name + '.html').then(function (res) {
      if (!res.ok) throw new Error('not found');
      return res.text();
    }).then(function (html) {
      var doc = new DOMParser().parseFromString(html, 'text/html');
      ['main', '.site-header'].forEach(function (sel) {
        var next = doc.querySelector(sel), now = document.querySelector(sel);
        if (next && now) now.replaceWith(document.importNode(next, true));
      });
      document.title = doc.title;
      document.body.setAttribute('data-page', name);
      here = name;
      hideTip();
      init();
      if (setHash) { try { location.hash = name === 'index' ? 'home' : name; } catch (e) { /* hash not writable here */ } }
      scrollToId(anchor);
    }).catch(function () {
      location.href = name + '.html' + (anchor ? '#' + anchor : '');
    });
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[href]') : null;
    if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey) return;
    var href = a.getAttribute('href');
    if (href.charAt(0) === '#') {
      e.preventDefault();
      scrollToId(href.slice(1));
      return;
    }
    var m = /^([a-z-]+)\.html(?:#([\w-]+))?$/.exec(href);
    if (m && PAGES.indexOf(m[1]) > -1) {
      e.preventDefault();
      if (m[1] === here) scrollToId(m[2]); else load(m[1], m[2], true);
    }
  });

  function fromHash() {
    var h = location.hash.slice(1), name = h === 'home' ? 'index' : h;
    if (PAGES.indexOf(name) > -1 && name !== here) load(name, null, false);
  }
  addEventListener('hashchange', fromHash);
  fromHash();
})();
