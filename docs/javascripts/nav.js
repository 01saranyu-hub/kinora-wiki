/* Menu items for pages that are not written yet: not clickable, skipped by keyboard. */
document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll('a[href="#"]').forEach(function (a) {
    a.setAttribute("aria-disabled", "true");
    a.setAttribute("tabindex", "-1");
  });
});
