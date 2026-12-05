/* Language choice: saved choice > browser language (Thai -> Thai, otherwise English). */
(function () {
  var KEY = "kinora-wiki-lang", here = document.documentElement.lang || "th";
  function save(l) { try { localStorage.setItem(KEY, l); } catch (e) {} }
  function saved() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  // remember a manual choice made with the language switcher
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[hreflang]");
    if (a) save(a.getAttribute("hreflang"));
  });
  var want = saved();
  if (!want) {
    var langs = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || "th"];
    want = langs.some(function (l) { return /^th/i.test(l); }) ? "th" : "en";
  }
  if (want !== here) {
    var alt = document.querySelector('link[rel="alternate"][hreflang="' + want + '"]');
    if (alt && alt.href) { location.replace(alt.href); }
  }
})();
