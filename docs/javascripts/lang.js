/* Language choice.
   - Clicking the language switcher saves the choice.
   - Automatic redirect happens only on the Thai home page: to English when the saved choice
     is English, or, with nothing saved, when the browser's first language is not Thai.
   - Every other page (deep Thai links, all /en/ pages, the 404 page) stays where the link points. */
(function () {
  var KEY = "kinora-wiki-lang";
  function save(l) { try { localStorage.setItem(KEY, l); } catch (e) {} }
  function saved() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[hreflang]");
    if (a) save(a.getAttribute("hreflang"));
  });
  if ((document.documentElement.lang || "th") !== "th") return;
  var page = document.querySelector('link[rel="canonical"]');
  var home = document.querySelector('a[data-md-component="logo"]');
  if (!page || !home || new URL(page.href).pathname !== new URL(home.href).pathname) return;
  var want = saved();
  if (!want) {
    var first = (navigator.languages && navigator.languages[0]) || navigator.language || "th";
    want = /^th/i.test(first) ? "th" : "en";
  }
  if (want === "th") return;
  var alt = document.querySelector('link[rel="alternate"][hreflang="' + want + '"]');
  if (alt && alt.href) location.replace(alt.href + location.search + location.hash);
})();
