/* Lagezettel: Drucken und Link teilen. Ohne Skript bleiben die Knöpfe verborgen, der Zettel selbst ist fertiges HTML. */
(function () {
  "use strict";
  var d = document.getElementById("lz-druck"), t = document.getElementById("lz-teilen"), adresse = location.origin + location.pathname;
  if (window.print) { d.hidden = false; d.addEventListener("click", function () { window.print(); }); }
  if (!navigator.share && !navigator.clipboard) return;
  t.hidden = false;
  t.addEventListener("click", function () {
    if (navigator.share) { navigator.share({ title: document.title, url: adresse }).catch(function () { /* abgebrochen */ }); return; }
    navigator.clipboard.writeText(adresse).then(function () {
      var alt = t.textContent; t.textContent = t.getAttribute("data-ok"); setTimeout(function () { t.textContent = alt; }, 1600);
    }, function () { });
  });
})();
