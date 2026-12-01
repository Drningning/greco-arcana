/* Greco Arcana: site-wide behaviour (v1)
   - the "Book a Reading" header menu (hover, keyboard and touch)
   - click-to-load lecture videos in the closing section
   - pre-selecting the right service in the homepage inquiry form
   Netlify caches /assets/js/* for a year: save changes as site-v2.js. */
(function () {
  "use strict";

  /* ---------- Book a Reading menu ---------- */
  var coarse = window.matchMedia && window.matchMedia("(hover: none)").matches;
  document.querySelectorAll("[data-ga-book]").forEach(function (box) {
    var btn = box.querySelector(".ga-book-btn");
    var menu = box.querySelector(".ga-book-menu");
    if (!btn || !menu) return;
    function set(open) {
      box.classList.toggle("is-open", open);
      box.classList.toggle("is-dismissed", !open);
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    }
    box.addEventListener("mouseenter", function () { box.classList.remove("is-dismissed"); btn.setAttribute("aria-expanded", "true"); });
    box.addEventListener("mouseleave", function () { box.classList.remove("is-open"); btn.setAttribute("aria-expanded", "false"); });
    box.addEventListener("focusin", function () { box.classList.remove("is-dismissed"); btn.setAttribute("aria-expanded", "true"); });
    box.addEventListener("focusout", function (ev) { if (!box.contains(ev.relatedTarget)) set(false); box.classList.remove("is-dismissed"); });
    btn.addEventListener("click", function (ev) {
      // On touch screens the first tap opens the menu; the second follows the link.
      if (coarse && !box.classList.contains("is-open")) { ev.preventDefault(); set(true); }
    });
    box.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape") { set(false); btn.focus(); }
      if (ev.key === "ArrowDown" && document.activeElement === btn) { ev.preventDefault(); set(true); var a = menu.querySelector("a"); if (a) a.focus(); }
    });
    document.addEventListener("click", function (ev) { if (!box.contains(ev.target)) { box.classList.remove("is-open"); btn.setAttribute("aria-expanded", "false"); } });
  });

  /* ---------- click-to-load videos ---------- */
  document.querySelectorAll(".ga-yt[data-yt]").forEach(function (box) {
    var b = box.querySelector(".ga-yt-play");
    if (!b) return;
    b.addEventListener("click", function () {
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(box.getAttribute("data-yt")) + "?autoplay=1&rel=0";
      f.title = b.getAttribute("aria-label").replace(/^Play video: /, "");
      f.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
      f.setAttribute("allowfullscreen", "");
      box.innerHTML = "";
      box.appendChild(f);
      f.focus();
    });
  });

  /* ---------- pre-select a service in the inquiry form ---------- */
  var select = document.getElementById("service");
  function choose(value) {
    if (!select || !value) return false;
    for (var i = 0; i < select.options.length; i++) {
      if (select.options[i].value === value) { select.value = value; select.dispatchEvent(new Event("change", { bubbles: true })); return true; }
    }
    return false;
  }
  if (select) {
    try {
      var p = new URLSearchParams(window.location.search).get("service");
      if (p) choose(p);
    } catch (err) { /* older browsers: the form still works without pre-selection */ }
    // Same-page links (the homepage) choose the service without reloading.
    document.addEventListener("click", function (ev) {
      var a = ev.target.closest && ev.target.closest("a[data-service]");
      if (!a) return;
      var href = a.getAttribute("href") || "";
      if (href.indexOf("#contact") === -1) return;
      if (href.charAt(0) === "#" || href.indexOf("/?") === 0 || href.indexOf("/#") === 0) {
        if (choose(a.getAttribute("data-service"))) {
          ev.preventDefault();
          var target = document.getElementById("contact");
          if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
          if (history.replaceState) history.replaceState(null, "", "#contact");
          setTimeout(function () { select.focus({ preventScroll: true }); }, 600);
        }
      }
    });
  }
})();
