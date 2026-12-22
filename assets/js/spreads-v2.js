/* Learn Tarot Spreads: the deck choice, the one-card question and the number calculator.
   Saved under a new file name when changed, because /assets/js/* is cached for a year. */
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // Keep the current tab in view on narrow screens
  var tab = $('.ts-subnav [aria-current]');
  if (tab) { var ul = tab.closest('ul'); ul.scrollLeft = tab.offsetLeft - ul.offsetLeft - 20; }

  // Pick a deck: show that deck's spreads directly beneath the choices. The address keeps the
  // choice (#any, #rota, #hermetic), so Back and shared links work. Without this script the
  // choices are ordinary links and every deck's spreads are on the page.
  var groups = $$('[data-deck-group]');
  if (groups.length) {
    var links = $$('[data-deck-link]');
    var showDeck = function () {
      var id = location.hash.slice(1);
      if (!groups.some(function (g) { return g.id === id; })) id = 'any';
      groups.forEach(function (g) { g.hidden = g.id !== id; });
      links.forEach(function (a) { if (a.dataset.deckLink === id) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    };
    links.forEach(function (a) {
      a.addEventListener('click', function (ev) {
        if (ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
        ev.preventDefault();
        history.pushState(null, '', '#' + a.dataset.deckLink);
        showDeck();
        // On a small screen the choices fill the view, so bring the spreads up to meet the reader.
        var g = document.getElementById(a.dataset.deckLink);
        if (g.getBoundingClientRect().top > innerHeight * 0.6) g.scrollIntoView({ block: 'start' });
      });
    });
    addEventListener('popstate', showDeck);
    showDeck();
    if (location.hash) scrollTo(0, 0);
  }

  var pick = $('[data-pick]');
  if (pick) {
    var last = -1; pick.hidden = false;
    $('button', pick).addEventListener('click', function () {
      var li = $$('.ts-dailies li'), i;
      do { i = Math.floor(Math.random() * li.length); } while (i === last);
      last = i;
      li.forEach(function (x, k) { x.classList.toggle('is-picked', k === i); });
      li[i].setAttribute('tabindex', '-1'); li[i].focus({ preventScroll: true });
      li[i].scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    });
  }

  var calc = $('[data-calc]');
  if (calc) {
    calc.hidden = false;
    var name = $('#tc-name'), date = $('#tc-date'), ys = $('[data-ys]'), yVowel = [];
    var sumDigits = function (s) { return String(s).split('').reduce(function (a, d) { return a + Number(d); }, 0); };
    var chain = function (n) { var c = [n]; while (n > 9) { n = sumDigits(n); c.push(n); } return c; };
    var show = function (k, n) {
      var el = $('[data-r="' + k + '"]'); el.textContent = '';
      if (!n) return;
      var c = chain(n); el.textContent = c[c.length - 1];
      if (c.length > 1) { var s = document.createElement('small'); s.textContent = 'from ' + c.slice(0, -1).join(', then '); el.appendChild(s); }
    };
    var letters = function () { return name.value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toUpperCase().replace(/[^A-Z]/g, ''); };
    var run = function () {
      var soul = 0, outer = 0, yi = 0;
      letters().split('').forEach(function (ch) {
        var v = (ch.charCodeAt(0) - 65) % 9 + 1;
        var vowel = 'AEIOU'.indexOf(ch) > -1 || (ch === 'Y' && yVowel[yi++]);
        if (vowel) soul += v; else outer += v;
      });
      show('soul', soul); show('outer', outer); show('destiny', soul + outer);
      var d = date.value.split('-');
      show('life', d.length === 3 && Number(d[0]) > 999 ? Number(d[1]) + Number(d[2]) + sumDigits(Number(d[0])) : 0);
    };
    var drawY = function () {
      var n = (letters().match(/Y/g) || []).length;
      while (yVowel.length < n) yVowel.push(true);
      yVowel.length = n;
      $('[data-y]').hidden = !n; ys.textContent = '';
      yVowel.forEach(function (v, i) {
        var b = document.createElement('button'); b.type = 'button';
        var lab = function () { b.textContent = (n > 1 ? 'Y number ' + (i + 1) : 'Y') + ': ' + (yVowel[i] ? 'vowel' : 'consonant'); };
        lab(); b.addEventListener('click', function () { yVowel[i] = !yVowel[i]; lab(); run(); }); ys.appendChild(b);
      });
    };
    name.addEventListener('input', function () { drawY(); run(); });
    date.addEventListener('input', run);
    calc.addEventListener('submit', function (ev) { ev.preventDefault(); });
  }
})();
