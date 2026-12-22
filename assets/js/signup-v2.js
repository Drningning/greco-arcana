/* Greco Arcana: newsletter sign-up window, offering The Art of Reading Tarot (PDF).
 *
 * It opens by itself once, after a visitor has spent WAIT seconds on a page and has scrolled.
 * A click outside it, the X, "No thanks" or Escape closes it, and it then stays away for QUIET_DAYS.
 * It never opens for someone who has signed up, over a playing video, or while someone is typing.
 * Links marked data-ga-signup open it at any time; without JavaScript they lead to /newsletter/.
 * Sign-ups go to the "newsletter" form in Netlify Forms (the form itself is on /newsletter/).
 * Saved under a new file name when changed, because /assets/js/* is cached for a year.
 */
(function () {
  var WAIT = 20, QUIET_DAYS = 90, KEY = 'ga_signup', PDF = '/downloads/the-art-of-reading-tarot.pdf';
  if (!window.HTMLDialogElement) return;
  var path = location.pathname, dlg, auto = false;
  function get() { try { return JSON.parse(localStorage.getItem(KEY) || 'null') || {}; } catch (e) { return {}; } }
  function set(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {} }
  function track(n) { if (typeof window.gtag === 'function') window.gtag('event', n, { source_page: path }); }

  function build() {
    dlg = document.createElement('dialog');
    dlg.className = 'ga-su';
    dlg.setAttribute('aria-labelledby', 'ga-su-h');
    dlg.innerHTML = '<button type="button" class="ga-su-x" aria-label="Close">×</button><div class="ga-su-in">' +
      '<div class="ga-su-pic"><img src="/assets/img/spreads/art-of-reading-tarot-cover.webp" alt="Cover of The Art of Reading Tarot by Joseph Greco" width="720" height="932"></div>' +
      '<div class="ga-su-txt"><h2 id="ga-su-h" tabindex="-1">The Art of Reading Tarot, free to download</h2>' +
      '<p>Leave your email and download my illustrated handbook: 32 spreads, 12 daily questions and the keys to reading them, ready to print.</p>' +
      '<form novalidate><label for="ga-su-email">Email address</label><div class="ga-su-line"><input id="ga-su-email" name="email" type="email" required autocomplete="email">' +
      '<button class="ga-su-go">Get the handbook</button></div><p class="ga-su-err" role="alert"></p></form>' +
      '<p class="ga-su-fine">You’ll also receive my monthly newsletter, which is the only thing I use your email for. I don’t sell your information to anyone, and you can unsubscribe at any time.</p>' +
      '<button type="button" class="ga-su-no">No thanks</button></div></div>';
    document.body.appendChild(dlg);
    dlg.querySelector('.ga-su-x').addEventListener('click', close);
    dlg.querySelector('.ga-su-no').addEventListener('click', close);
    var downOutside = false;
    dlg.addEventListener('pointerdown', function (ev) { downOutside = ev.target === dlg; });
    dlg.addEventListener('click', function (ev) { if (ev.target === dlg && downOutside) close(); });
    dlg.addEventListener('close', function () { if (!get().joined) set({ closed: Date.now() }); });
    dlg.querySelector('form').addEventListener('submit', submit);
  }
  function close() { dlg.close(); }
  function open(ev) {
    if (!dlg) build();
    if (dlg.open) return;
    dlg.showModal();
    // Opened by itself: focus the heading, so no phone keyboard springs up.
    var target = ev ? dlg.querySelector('#ga-su-email') : dlg.querySelector('h2');
    if (target) target.focus();
  }
  function submit(ev) {
    ev.preventDefault();
    var f = ev.target, input = f.email, err = f.querySelector('.ga-su-err'), btn = f.querySelector('.ga-su-go');
    err.textContent = '';
    input.value = input.value.trim();
    if (!input.value || !input.checkValidity()) { err.textContent = 'Enter an email address, such as name@example.com.'; input.focus(); return; }
    btn.disabled = true; btn.textContent = 'Sending…';
    fetch('/newsletter/', {
      method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({ 'form-name': 'newsletter', subject: 'New newsletter signup on grecoarcana.com', source_page: path, 'bot-field': '', email: input.value }).toString()
    }).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      set({ joined: Date.now() }); track('newsletter_signup');
      var t = dlg.querySelector('.ga-su-txt'); t.classList.add('ga-su-done');
      t.innerHTML = '<h2 id="ga-su-h" tabindex="-1">Your handbook is ready</h2><p>Thank you for joining. The PDF is 30 pages and prints on letter paper.</p>' +
        '<a class="ga-su-go" href="' + PDF + '" download>Download the handbook</a><button type="button" class="ga-su-no">Close</button>';
      t.querySelector('.ga-su-no').addEventListener('click', close);
      t.querySelector('h2').focus();
    }).catch(function () {
      btn.disabled = false; btn.textContent = 'Get the handbook';
      err.textContent = 'Your email didn’t go through. Check your connection and try again.';
    });
  }

  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('[data-ga-signup]');
    if (!a || ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
    ev.preventDefault();
    if (get().joined) { location.href = '/newsletter/thank-you/'; return; }
    open(ev);
  });
  if (path.indexOf('/newsletter/thank-you') === 0) { set({ joined: Date.now() }); return; }

  // Opening by itself
  var s = get();
  if (s.joined || (s.closed && Date.now() - s.closed < QUIET_DAYS * 864e5)) return;
  if (/^\/(newsletter|thank-you|silver-temple\/request-admission|tarot-spreads\/getting-started)/.test(path) || location.hash === '#contact' || location.hash === '#pricing') return;
  var start = Date.now(), scrolled = false;
  addEventListener('scroll', function () { if (scrollY > 300) scrolled = true; }, { passive: true });
  var timer = setInterval(function () {
    if (auto || (dlg && dlg.open)) { clearInterval(timer); return; }
    if (!scrolled || document.hidden || Date.now() - start < WAIT * 1000) return;
    var el = document.activeElement;
    if (el && /^(INPUT|TEXTAREA|SELECT|IFRAME)$/.test(el.tagName)) return;
    if (document.querySelector('.ga-yt iframe, .mobile-open, .is-open')) return;
    var now = get(); // another tab may have closed it already
    if (now.joined || now.closed) { clearInterval(timer); return; }
    auto = true; clearInterval(timer); open();
  }, 1000);
})();
