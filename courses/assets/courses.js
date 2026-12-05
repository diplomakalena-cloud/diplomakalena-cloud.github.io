/* إجابات المساقات الجانبية — search, sharing and branded answer images */
(function () {
  'use strict';
  var canon = document.querySelector('link[rel=canonical]');
  var SITE = canon ? new URL(canon.href).origin : location.origin;
  var BRAND = 'دبلومك علينا';
  var TOUCH = matchMedia('(pointer:coarse)').matches;

  /* ---------- Arabic-friendly search ---------- */
  var MARKS = /[ً-ٰٟـ]/g;
  function norm(s) {
    return (s || '').replace(MARKS, '')
      .replace(/[أإآٱ]/g, 'ا').replace(/ة/g, 'ه').replace(/[ىئ]/g, 'ي').replace(/ؤ/g, 'و')
      .replace(/[^ء-يa-zA-Z0-9\s]/g, ' ').replace(/\s+/g, ' ').trim().toLowerCase();
  }
  function tokens(q) { return norm(q).split(' ').filter(function (t) { return t.length > 1 || /\d/.test(t); }); }
  var CLS = { 'ا': '[اأإآٱ]', 'ه': '[هة]', 'ي': '[يىئ]', 'و': '[وؤ]' };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function highlight(text, toks) {
    var safe = esc(text);
    if (!toks.length) return safe;
    var parts = toks.slice().sort(function (a, b) { return b.length - a.length; }).map(function (t) {
      return t.split('').map(function (ch) { return CLS[ch] || ch.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); })
        .join('[\\u064B-\\u065F\\u0670\\u0640]*');
    });
    try { return safe.replace(new RegExp('(' + parts.join('|') + ')', 'gi'), '<mark>$1</mark>'); } catch (e) { return safe; }
  }
  function matches(hay, toks) { for (var i = 0; i < toks.length; i++) if (hay.indexOf(toks[i]) === -1) return false; return true; }
  function wire(field, onInput) {
    var input = field.querySelector('input'), clear = field.querySelector('.clear'), t;
    input.addEventListener('input', function () {
      field.classList.toggle('has', !!input.value);
      clearTimeout(t); t = setTimeout(function () { onInput(input.value); }, 90);
    });
    clear.addEventListener('click', function () { input.value = ''; field.classList.remove('has'); onInput(''); input.focus(); });
    var q = new URLSearchParams(location.search).get('q');
    if (q) { input.value = q; field.classList.add('has'); onInput(q); }
  }
  var YES = ['صح', 'نعم'], NO = ['خطأ', 'لا'];
  function kind(a) { return YES.indexOf(a) > -1 ? 'yes' : NO.indexOf(a) > -1 ? 'no' : 'txt'; }
  function parts(a) { return a.split('؛').map(function (p) { return p.trim(); }).filter(Boolean); }
  function ansLabel(a) {
    var n = parts(a).length;
    return a.indexOf('←') > -1 ? 'الترتيب الصحيح' : n > 2 ? 'الجواب (' + n + ' خيارات)' : n === 2 ? 'الجواب (خياران)' : 'الجواب';
  }
  function ansHTML(a) {
    var ps = parts(a);
    return ps.length < 2 ? '<strong>' + esc(a) + '</strong>' : '<ul class="parts">' + ps.map(function (p) { return '<li>' + esc(p) + '</li>'; }).join('') + '</ul>';
  }
  function ansText(a) {
    var ps = parts(a);
    return ps.length < 2 ? a : '\n' + ps.map(function (p) { return '• ' + p; }).join('\n');
  }
  function cardHTML(r, toks) {
    var k = kind(r.a);
    return '<article class="qc" id="r-' + r.id + '" data-a="' + esc(r.a) + '" data-c="' + esc(r.c) + '" data-u="' + r.u + '" data-z="' + esc(r.z) + '" data-qid="' + r.id + '">' +
      '<a class="r-src" href="' + r.u + '#' + r.id + '">' + esc(r.c) + ' · ' + esc(r.z) + '</a>' +
      '<div class="qc-q"><div class="q-body"><p class="q">' + highlight(r.q, toks) + '</p>' +
      (r.img ? '<img class="q-img" src="' + r.img + '" alt="صورة السؤال" loading="lazy" decoding="async">' : '') + '</div></div>' +
      '<div class="ans ' + k + '"><span class="mk"><svg class="i" aria-hidden="true"><use href="#' + (k === 'no' ? 'i-x' : 'i-check') + '"/></svg></span><div><small>' + ansLabel(r.a) + '</small>' + ansHTML(r.a) +
      (r.note ? '<span class="note">' + esc(r.note) + '</span>' : '') + '</div></div>' +
      '<div class="qc-act">' +
      '<button type="button" data-act="wa"><svg class="i wa" aria-hidden="true"><use href="#i-wa"/></svg>واتساب</button>' +
      '<button type="button" data-act="copy"><svg class="i" aria-hidden="true"><use href="#i-copy"/></svg>نسخ</button>' +
      '</div></article>';
  }

  /* Hub: search every question */
  var bankEl = document.getElementById('bank'), hubField = document.getElementById('hubFinder');
  if (bankEl && hubField) {
    var bank = JSON.parse(bankEl.textContent);
    bank.forEach(function (r) { r.n = norm(r.q + ' ' + r.a); });
    var out = document.getElementById('results');
    wire(hubField, function (val) {
      var toks = tokens(val);
      if (!toks.length) { out.innerHTML = ''; return; }
      var hits = bank.filter(function (r) { return matches(r.n, toks); });
      if (!hits.length) {
        out.innerHTML = '<p class="r-empty">ما لقينا هالسؤال. جرّب كلمتين مميزتين منه، أو <a href="https://wa.me/962779283635?text=' +
          encodeURIComponent('مرحبا، ما لقيت هالسؤال بإجابات المساقات: ' + val) + '" target="_blank" rel="noopener">ابعثلنا ياه</a> ومنضيفه.</p>';
        return;
      }
      var max = 20;
      out.innerHTML = '<p class="r-count">' + (hits.length > max ? 'أول ' + max + ' من ' : '') + hits.length + ' نتيجة</p>' +
        hits.slice(0, max).map(function (r) { return cardHTML(r, toks); }).join('');
    });
  }

  /* Course page: filter in place */
  var pageField = document.getElementById('pageFinder');
  if (pageField) {
    var items = [].slice.call(document.querySelectorAll('.qc'));
    items.forEach(function (el) { var q = el.querySelector('.q'); el._q = q; el._raw = q.textContent; el._n = norm(el._raw + ' ' + el.dataset.a); });
    var quizzes = [].slice.call(document.querySelectorAll('.quiz')), none = document.getElementById('noHit');
    wire(pageField, function (val) {
      var toks = tokens(val), shown = 0;
      items.forEach(function (el) {
        var ok = !toks.length || matches(el._n, toks);
        el.hidden = !ok; if (ok) shown++;
        el._q.innerHTML = highlight(el._raw, ok ? toks : []);
      });
      quizzes.forEach(function (z) { z.classList.toggle('empty', !z.querySelector('.qc:not([hidden])')); });
      none.classList.toggle('on', toks.length > 0 && shown === 0);
    });
  }

  /* ---------- Sharing ---------- */
  var toastEl;
  function toast(msg) {
    if (!toastEl) { toastEl = document.createElement('div'); toastEl.className = 'toast'; toastEl.setAttribute('role', 'status'); document.body.appendChild(toastEl); }
    toastEl.textContent = msg; toastEl.classList.add('on');
    clearTimeout(toastEl._t); toastEl._t = setTimeout(function () { toastEl.classList.remove('on'); }, 2400);
  }
  function copy(text, msg) {
    function fallback() {
      var ta = document.createElement('textarea'); ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch (e) {} ta.remove(); toast(msg);
    }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(function () { toast(msg); }, fallback);
    else fallback();
  }
  function openWA(text) { window.open('https://wa.me/?text=' + encodeURIComponent(text), '_blank', 'noopener'); }
  function nativeShare(data, orElse) {
    if (TOUCH && navigator.share) navigator.share(data).catch(function () {});
    else orElse();
  }
  function info(card) {
    var host = card.closest('[data-c]'), quiz = card.closest('[data-z]');
    var id = card.dataset.qid || card.id;
    return {
      course: host.dataset.c, quiz: quiz ? quiz.dataset.z : '',
      q: card.querySelector('.q').textContent.trim(), a: card.dataset.a,
      url: SITE + host.dataset.u + '#' + id
    };
  }
  function oneText(d) {
    return '📘 مساق: ' + d.course + '\n\n❓ ' + d.q + '\n✅ الجواب: ' + ansText(d.a) +
      '\n\nإجابات كل أسئلة المساق مجانًا على «' + BRAND + '»:\n' + d.url;
  }

  function quizData(sec) {
    return {
      quiz: sec.dataset.z,
      items: [].map.call(sec.querySelectorAll('.qc'), function (c, i) {
        var note = c.querySelector('.note');
        return { n: i + 1, q: c.querySelector('.q').textContent.trim(), a: c.dataset.a, note: note ? note.textContent.trim() : '' };
      })
    };
  }
  function quizText(course, g, url) {
    var lines = ['📘 إجابات ' + g.quiz + ' — مساق ' + course, ''];
    g.items.forEach(function (it) { lines.push(it.n + ') ' + it.q, '✅ ' + ansText(it.a).replace(/^\n/, ''), ''); });
    lines.push('━━━━━━━━━━', 'مجانًا من «' + BRAND + '»، إجابات كل المساقات:', url);
    return lines.join('\n');
  }

  document.addEventListener('click', function (ev) {
    var btn = ev.target.closest('[data-act],[data-share-page],[data-copy-link],[data-copy-quiz],[data-shots]');
    if (!btn) return;
    var pageUrl = SITE + location.pathname;
    if (btn.hasAttribute('data-share-page')) {
      var title = btn.closest('[data-share-title]').dataset.shareTitle;
      var txt = title + '، مجانًا على «' + BRAND + '» 👇\n' + pageUrl;
      nativeShare({ title: title, text: title + '، مجانًا على «' + BRAND + '»', url: pageUrl }, function () { openWA(txt); });
      return;
    }
    if (btn.hasAttribute('data-copy-link')) { copy(pageUrl, 'تم نسخ الرابط'); return; }
    var host = btn.closest('[data-c]') || document.querySelector('[data-c]');
    if (btn.hasAttribute('data-copy-quiz')) {
      var all = quizText(host.dataset.c, quizData(btn.closest('.quiz')), SITE + host.dataset.u);
      nativeShare({ text: all }, function () { copy(all, 'تم نسخ إجابات الاختبار كاملة، الصقها بالقروب'); });
      return;
    }
    if (btn.hasAttribute('data-shots')) {
      var secs = btn.dataset.shots === 'quiz' ? [btn.closest('.quiz')] : [].slice.call(document.querySelectorAll('.quiz'));
      shareAlbum(host.dataset.c, secs.map(quizData), SITE + host.dataset.u, btn);
      return;
    }
    var card = btn.closest('.qc'), d = info(card);
    if (btn.dataset.act === 'wa') openWA(oneText(d));
    else if (btn.dataset.act === 'copy') copy(oneText(d), 'تم نسخ السؤال مع جوابه');
  });

  /* ---------- Branded answer album (1080×1350 pages) ---------- */
  var logoP;
  function loadLogo() {
    if (!logoP) logoP = new Promise(function (res) { var i = new Image(); i.onload = function () { res(i); }; i.onerror = function () { res(null); }; i.src = '/logo.webp'; });
    return logoP;
  }
  function wrap(ctx, text, max) {
    var words = text.split(/\s+/), lines = [], line = '';
    words.forEach(function (w) {
      var test = line ? line + ' ' + w : w;
      if (ctx.measureText(test).width > max && line) { lines.push(line); line = w; } else line = test;
    });
    if (line) lines.push(line);
    return lines;
  }
  function rrect(ctx, x, y, w, h, r) {
    ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
  }
  var DISP = 'Alexandria, sans-serif', BODY = '"IBM Plex Sans Arabic", sans-serif';
  var W = 1080, H = 1350, M = 52, CW = W - M * 2;       // page + card width
  var PADC = 22, BADGE = 42, TW = CW - PADC * 2 - BADGE - 16;  // text width inside a card
  var QF = 29, QLH = 44, AF = 29, ALH = 42, NF = 23, NLH = 34, GAP = 14;
  var TOP = 256, BOTTOM = H - 128;                         // item area

  function measure(ctx, it) {
    ctx.font = '600 ' + QF + 'px ' + BODY;
    it.ql = wrap(ctx, it.q, TW);
    it.tf = kind(it.a) !== 'txt';
    if (it.tf) it.ah = 50;
    else {
      ctx.font = '700 ' + AF + 'px ' + DISP;
      var ps = parts(it.a);
      it.al = ps.length < 2 ? wrap(ctx, it.a, TW - 64) : [].concat.apply([], ps.map(function (p) { return wrap(ctx, p, TW - 92).map(function (l, i) { return (i ? '  ' : '• ') + l; }); }));
      it.ah = 18 + it.al.length * ALH;
    }
    ctx.font = '600 ' + NF + 'px ' + BODY;
    it.nl = it.note ? wrap(ctx, it.note, TW) : [];
    it.h = PADC + it.ql.length * QLH + 8 + it.ah + (it.nl.length ? 10 + it.nl.length * NLH : 0) + PADC - 4;
    return it.h;
  }
  function pack(items, limit) {
    var pages = [], cur = [], used = 0;
    items.forEach(function (it) {
      var need = (cur.length ? GAP : 0) + it.h;
      if (cur.length && used + need > limit) { pages.push(cur); cur = []; used = 0; need = it.h; }
      cur.push(it); used += need;
    });
    if (cur.length) pages.push(cur);
    return pages;
  }
  function paginate(items) {
    var avail = BOTTOM - TOP, pages = pack(items, avail);
    if (pages.length > 1) {   // same page count, but spread evenly so no page is left half-empty
      var n = pages.length, lo = 0, hi = avail;
      for (var k = 0; k < 18; k++) { var mid = (lo + hi) / 2; if (pack(items, mid).length <= n) hi = mid; else lo = mid; }
      pages = pack(items, hi);
    }
    return pages;
  }
  function background(x) {
    var g = x.createLinearGradient(0, 0, W * .5, H); g.addColorStop(0, '#0B4136'); g.addColorStop(.8, '#00211C');
    x.fillStyle = g; x.fillRect(0, 0, W, H);
    var r = x.createRadialGradient(W, 0, 0, W, 0, 900); r.addColorStop(0, 'rgba(191,149,63,.36)'); r.addColorStop(1, 'rgba(191,149,63,0)');
    x.fillStyle = r; x.fillRect(0, 0, W, H);
    var r2 = x.createRadialGradient(0, H, 0, 0, H, 800); r2.addColorStop(0, 'rgba(0,120,100,.32)'); r2.addColorStop(1, 'rgba(0,120,100,0)');
    x.fillStyle = r2; x.fillRect(0, 0, W, H);
    x.strokeStyle = 'rgba(191,149,63,.22)'; x.lineWidth = 2;
    x.beginPath(); x.moveTo(-40, 250); x.bezierCurveTo(300, 90, 760, 130, 1120, 360); x.stroke();
    x.beginPath(); x.moveTo(-40, 1250); x.bezierCurveTo(360, 1040, 760, 1090, 1120, 860); x.stroke();
  }
  function drawPage(page, meta, logo) {
    var cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    var x = cv.getContext('2d'); x.direction = 'rtl'; x.textBaseline = 'alphabetic';
    background(x);

    // header: logo (right), titles, page counter (left)
    if (logo) { var lh = 92, lw = lh * logo.naturalWidth / logo.naturalHeight; x.drawImage(logo, W - M - lw, 44, lw, lh); }
    x.textAlign = 'left'; x.direction = 'ltr';
    if (meta.total > 1) {
      var ct = meta.index + ' / ' + meta.total;
      x.font = '700 26px ' + DISP; var cw = x.measureText(ct).width + 40;
      rrect(x, M, 62, cw, 50, 25); x.fillStyle = 'rgba(243,223,162,.14)'; x.fill();
      x.strokeStyle = 'rgba(243,223,162,.4)'; x.lineWidth = 1.5; x.stroke();
      x.fillStyle = '#F3DFA2'; x.fillText(ct, M + 20, 96);
    }
    x.direction = 'rtl'; x.textAlign = 'right';
    var title = 'إجابات ' + meta.course, tsz = 42;
    do { x.font = '800 ' + tsz + 'px ' + DISP; tsz -= 2; } while (x.measureText(title).width > CW && tsz >= 24);
    x.fillStyle = '#F3DFA2'; x.fillText(title, W - M, 192);
    x.font = '600 27px ' + BODY; x.fillStyle = 'rgba(245,239,224,.78)';
    x.fillText(meta.quiz + ' · كل سؤال بجوابه الصحيح', W - M, 236);

    // items: spread a little and centre the stack in the free area
    var used = page.reduce(function (s, it) { return s + it.h; }, 0) + GAP * (page.length - 1);
    var extra = BOTTOM - TOP - used, gap = GAP + (page.length > 1 ? Math.min(18, extra / page.length) : 0);
    var y = TOP + Math.max(0, (BOTTOM - TOP - used - (gap - GAP) * (page.length - 1)) / 2);
    page.forEach(function (it) {
      rrect(x, M, y, CW, it.h, 26); x.fillStyle = '#FFFCF6'; x.fill();
      var rx = W - M - PADC;
      // number badge
      x.beginPath(); x.arc(rx - BADGE / 2, y + PADC + BADGE / 2 - 4, BADGE / 2, 0, Math.PI * 2); x.fillStyle = 'rgba(191,149,63,.18)'; x.fill();
      x.textAlign = 'center'; x.font = '800 22px ' + DISP; x.fillStyle = '#8A6420';
      x.fillText(String(it.n), rx - BADGE / 2, y + PADC + BADGE / 2 + 4);
      x.textAlign = 'right';
      var tx = rx - BADGE - 16;
      x.font = '600 ' + QF + 'px ' + BODY; x.fillStyle = '#10302A';
      it.ql.forEach(function (l, i) { x.fillText(l, tx, y + PADC + 28 + i * QLH); });
      var ay = y + PADC + it.ql.length * QLH + 8;
      if (it.tf) {
        var yes = kind(it.a) === 'yes', label = (yes ? '✓  ' : '✗  ') + it.a;
        x.font = '800 30px ' + DISP; var pw = x.measureText(label).width + 48;
        rrect(x, tx - pw, ay, pw, 50, 25); x.fillStyle = yes ? '#0F7A55' : '#B23B2E'; x.fill();
        x.fillStyle = '#FFFFFF'; x.fillText(label, tx - 24, ay + 36);
      } else {
        rrect(x, M + PADC, ay, tx - M - PADC, it.ah, 16); x.fillStyle = '#DCEFE5'; x.fill();
        x.fillStyle = '#0F7A55'; x.font = '800 28px ' + DISP; x.fillText('✓', tx - 18, ay + 9 + 31);
        x.font = '700 ' + AF + 'px ' + DISP; x.fillStyle = '#06392D';
        it.al.forEach(function (l, i) { x.fillText(l, tx - 58, ay + 9 + 31 + i * ALH); });
      }
      if (it.nl.length) {
        x.font = '600 ' + NF + 'px ' + BODY; x.fillStyle = '#8A6420';
        it.nl.forEach(function (l, i) { x.fillText(l, tx, ay + it.ah + 10 + 26 + i * NLH); });
      }
      y += it.h + gap;
    });

    // footer
    x.textAlign = 'center';
    x.font = '600 27px ' + BODY; x.fillStyle = 'rgba(245,239,224,.85)';
    x.fillText('إجابات كل المساقات مجانًا على «' + BRAND + '»', W / 2, H - 78);
    x.direction = 'ltr'; x.font = '700 26px ' + DISP; x.fillStyle = '#F3DFA2';
    x.fillText(SITE.replace(/^https?:\/\//, '') + '/courses', W / 2, H - 38);
    return new Promise(function (res) { cv.toBlob(res, 'image/png'); });
  }
  async function buildAlbum(course, groups) {
    var sample = course + groups.map(function (g) { return g.quiz + g.items.map(function (i) { return i.q + i.a; }).join(''); }).join('');
    await Promise.all([
      document.fonts.load('800 40px Alexandria', sample), document.fonts.load('700 29px Alexandria', sample),
      document.fonts.load('600 29px "IBM Plex Sans Arabic"', sample)
    ]).catch(function () {});
    var logo = await loadLogo();
    var mctx = document.createElement('canvas').getContext('2d'); mctx.direction = 'rtl';
    var pages = [];
    groups.forEach(function (g) {
      g.items.forEach(function (it) { measure(mctx, it); });
      paginate(g.items).forEach(function (p) { pages.push({ quiz: g.quiz, items: p }); });
    });
    var blobs = [];
    for (var i = 0; i < pages.length; i++) {
      blobs.push(await drawPage(pages[i].items, { course: course, quiz: pages[i].quiz, index: i + 1, total: pages.length }, logo));
    }
    return blobs;
  }

  var dlg;
  function dialog() {
    if (dlg) return dlg;
    dlg = document.createElement('dialog'); dlg.className = 'shot'; dlg.setAttribute('aria-label', 'صور الإجابات');
    dlg.innerHTML = '<div class="shot-box"><p class="shot-h"></p><div class="shot-strip" tabindex="0"></div><div class="shot-act">' +
      '<button class="btn btn-green" type="button" data-s="share"><svg class="i" aria-hidden="true"><use href="#i-share"/></svg>شارك الصور</button>' +
      '<button class="btn btn-line" type="button" data-s="dl"><svg class="i" aria-hidden="true"><use href="#i-dl"/></svg>نزّلها</button></div>' +
      '<button class="shot-x" type="button" data-s="x" aria-label="إغلاق"><svg class="i" aria-hidden="true"><use href="#i-x"/></svg></button></div>';
    document.body.appendChild(dlg);
    dlg.addEventListener('click', function (ev) {
      if (ev.target === dlg || ev.target.closest('[data-s="x"]')) { dlg.close(); return; }
      if (ev.target.closest('[data-s="share"]') && dlg._files) navigator.share({ files: dlg._files, text: dlg._text }).catch(function () {});
      if (ev.target.closest('[data-s="dl"]') && dlg._urls) {
        dlg._urls.forEach(function (u, i) {
          setTimeout(function () { var a = document.createElement('a'); a.href = u; a.download = dlg._files[i].name; document.body.appendChild(a); a.click(); a.remove(); }, i * 350);
        });
      }
    });
    return dlg;
  }
  async function shareAlbum(course, groups, url, btn) {
    var label = btn.innerHTML; btn.disabled = true; btn.lastChild.textContent = 'لحظة، عم نجهّز الصور…';
    try {
      var blobs = await buildAlbum(course, groups);
      var slug = (url.match(/courses\/([^/]+)/) || [, 'courses'])[1];
      var files = blobs.map(function (b, i) { return new File([b], 'dublomak-' + slug + '-' + (i + 1) + '.png', { type: 'image/png' }); });
      var dl = dialog();
      (dl._urls || []).forEach(URL.revokeObjectURL);
      dl._urls = blobs.map(function (b) { return URL.createObjectURL(b); });
      dl._files = files;
      dl._text = 'إجابات مساق ' + course + '، مجانًا على «' + BRAND + '»:\n' + url;
      dl.querySelector('.shot-h').textContent = files.length > 1 ? files.length + ' صور، اسحب لتشوفها كلها' : 'صورة الإجابات';
      dl.querySelector('.shot-strip').innerHTML = dl._urls.map(function (u, i) {
        return '<img src="' + u + '" alt="صفحة ' + (i + 1) + ' من إجابات ' + esc(course) + '">';
      }).join('');
      var canFiles = navigator.canShare && navigator.canShare({ files: files });
      dl.querySelector('[data-s="share"]').hidden = !canFiles;
      dl.querySelector('[data-s="dl"]').lastChild.textContent = files.length > 1 ? 'نزّل الصور' : 'نزّلها';
      dl.showModal();
    } finally { btn.disabled = false; btn.innerHTML = label; }
  }
})();
