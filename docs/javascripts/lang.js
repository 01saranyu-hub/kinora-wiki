/* Language: manual switch always wins and is remembered.
   Auto-redirect happens only from a Thai page, only for a first-language that is not Thai,
   and only on real pages (rel=canonical). A link to /en/ is never bounced back to Thai. */
(function () {
  var KEY = "kinora-wiki-lang";
  function save(l) { try { localStorage.setItem(KEY, l); } catch (e) {} }
  function saved() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[hreflang]");
    if (a) save(a.getAttribute("hreflang"));
  });
  if ((document.documentElement.lang || "th") !== "th") return;
  if (!document.querySelector('link[rel="canonical"]')) return;
  var want = saved();
  if (!want) {
    var first = (navigator.languages && navigator.languages[0]) || navigator.language || "th";
    want = /^th/i.test(first) ? "th" : "en";
  }
  if (want === "th") return;
  var alt = document.querySelector('link[rel="alternate"][hreflang="' + want + '"]');
  if (alt && alt.href) location.replace(alt.href + location.search + location.hash);
})();
