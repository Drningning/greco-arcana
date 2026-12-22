/* Learn Tarot Spreads: the spread finder, the daily question and the number calculator.
   Saved under a new file name when changed, because /assets/js/* is cached for a year. */
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // Keep the current tab in view on narrow screens
  var tab = $('.ts-subnav [aria-current]');
  if (tab) { var ul = tab.closest('ul'); ul.scrollLeft = tab.offsetLeft - ul.offsetLeft - 20; }

  var finder = $('[data-finder]');
  if (finder) {
    var keys = ['deck', 'topic', 'n'], state = {}, q = new URLSearchParams(location.search);
    keys.forEach(function (k) {
      var v = q.get(k) || '';
      state[k] = $$('[data-filter="' + k + '"]').some(function (b) { return b.dataset.value === v; }) ? v : '';
    });
    var cards = $$('.ts-group[data-group] .ts-card');
    var draw = function () {
      var shown = 0;
      cards.forEach(function (c) {
        var ok = (!state.deck || c.dataset.deck === state.deck) && (!state.n || c.dataset.n === state.n) &&
          (!state.topic || c.dataset.topics.split(' ').indexOf(state.topic) > -1);
        c.hidden = !ok; shown += ok;
      });
      $$('.ts-group[data-group]').forEach(function (g) { g.hidden = !$('.ts-card:not([hidden])', g); });
      $$('[data-filter]').forEach(function (b) { b.setAttribute('aria-pressed', String(state[b.dataset.filter] === b.dataset.value)); });
      var any = keys.some(function (k) { return state[k]; });
      $('.ts-daily').hidden = any;
      $('[data-empty]').hidden = shown > 0;
      $('[data-count]').textContent = any ? shown + (shown === 1 ? ' spread' : ' spreads') : 'Showing all ' + shown + ' spreads';
      return any;
    };
    var save = function () {
      var p = new URLSearchParams(location.search);
      keys.forEach(function (k) { if (state[k]) p.set(k, state[k]); else p.delete(k); });
      var s = p.toString();
      history.replaceState(null, '', location.pathname + (s ? '?' + s : ''));
    };
    finder.hidden = false;
    finder.addEventListener('submit', function (ev) { ev.preventDefault(); });
    finder.addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-filter]');
      if (!b) return;
      state[b.dataset.filter] = b.dataset.value; draw(); save();
    });
    $('[data-reset]').addEventListener('click', function () { keys.forEach(function (k) { state[k] = ''; }); draw(); save(); });
    draw();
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
