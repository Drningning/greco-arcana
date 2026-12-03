/* Greco Arcana: lead attribution for the Hidden New Jersey town pages.
 *
 * - On a town page (<body data-town="...">), remember the page and town for this visit,
 *   and send a "book_reading_click" event when a booking or inquiry link is clicked.
 * - On the inquiry form, fill the hidden source_page and source_town fields, so Netlify
 *   records them with each successful submission. On submit, mark the lead as pending.
 * - On the thank-you page (reached only after a successful submission), send one
 *   "generate_lead" event with the source page and town, then clear the mark.
 *
 * Only page paths and town names are sent to analytics: never inquiry text or contact details.
 * Saved under a new file name because /assets/js/* is cached for a year.
 */
(function () {
  var KEY = "ga_lead_src", PENDING = "ga_lead_pending";
  function store() { try { return window.sessionStorage; } catch (e) { return null; } }
  function read(k) { var s = store(); if (!s) return null; try { return JSON.parse(s.getItem(k) || "null"); } catch (e) { return null; } }
  function write(k, v) { var s = store(); if (!s) return; try { if (v === null) s.removeItem(k); else s.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function send(name, params) { if (typeof window.gtag === "function") window.gtag("event", name, params); }

  var town = document.body && document.body.getAttribute("data-town");
  var path = window.location.pathname;

  // 1. Town pages
  if (town) {
    write(KEY, { page: path, town: town });
    document.addEventListener("click", function (ev) {
      var a = ev.target.closest && ev.target.closest("a[href]");
      if (!a) return;
      var href = a.getAttribute("href") || "";
      if (href.indexOf("#pricing") === -1 && href.indexOf("#contact") === -1) return;
      send("book_reading_click", {
        source_page: path,
        source_town: town,
        link_location: a.getAttribute("data-book") || "page",
        transport_type: "beacon"
      });
    });
  }

  // 2. The inquiry form (homepage)
  var form = document.getElementById("contactForm");
  if (form) {
    var src = read(KEY) || {};
    try {
      var q = new URLSearchParams(window.location.search);
      if (q.get("src_page")) src.page = q.get("src_page");
      if (q.get("src_town")) src.town = q.get("src_town");
    } catch (e) {}
    var fp = form.querySelector('input[name="source_page"]'), ft = form.querySelector('input[name="source_town"]');
    if (fp && src.page) fp.value = src.page;
    if (ft && src.town) ft.value = src.town;
    form.addEventListener("submit", function () {
      write(PENDING, { page: (fp && fp.value) || "", town: (ft && ft.value) || "" });
    });
  }

  // 3. Thank-you page: the submission succeeded
  if (/\/thank-you(\.html)?$/.test(path)) {
    var lead = read(PENDING);
    if (lead) {
      send("generate_lead", { source_page: lead.page || "(direct)", source_town: lead.town || "(none)" });
      write(PENDING, null);
    }
  }
})();
