/* Menü /skins: eine Auswahl für die Optik der Seite, wie Skins bei Winamp. Immer nur ein Skin zugleich.
   Klar (Standard), Alarm (dezent/kräftig, modus.js), Matrix (dezent/kräftig, matrix.js), die übrigen in skins.css.
   Reine Optik: keine Daten, keine Netzwerkzugriffe; die Wahl liegt nur im Browser (localStorage). */
(function () {
  "use strict";
  var box = document.querySelector(".dd-skin");
  if (!box || !window.__skin) return;
  var knoepfe = [].slice.call(box.querySelectorAll("button[data-skin]"));
  function aktuell() {
    var m = window.__matrix ? window.__matrix.stufe() : 0, a = window.__skin.alarm();
    if (window.__skin.name() !== "klar") return window.__skin.name();
    if (m) return "matrix" + m;
    if (a) return "alarm" + a;
    return "klar";
  }
  function zeige() {
    var k = aktuell();
    knoepfe.forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-skin") === k ? "true" : "false"); });
  }
  function waehle(k) {
    window.__skin.setzeAlarm(k === "alarm1" ? 1 : k === "alarm2" ? 2 : 0);
    if (window.__matrix) window.__matrix.setze(k === "matrix1" ? 1 : k === "matrix2" ? 2 : 0);
    window.__skin.setze(/^(alarm|matrix)[12]$/.test(k) ? "klar" : k);
    zeige();
  }
  knoepfe.forEach(function (b) { b.addEventListener("click", function () { waehle(b.getAttribute("data-skin")); }); });
  zeige();
})();
