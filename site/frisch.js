/* Frisch halten, nur in der Home-Bildschirm-App (ohne Browserleiste).
   1. Ganz oben nach unten ziehen: ein runder Anzeiger folgt dem Finger, füllt sich, dann lädt die Seite neu.
   2. Kehrt man nach mindestens 30 Sekunden zurück, prüft die Seite leise per HEAD, ob es eine neue Fassung gibt.
   Im normalen Browser tut die Datei nichts. Eigene Gesten der Seite (Regler, Wischen, Tabellen, Diagramme) haben Vorrang.
   Kein Tracking, Anfragen gehen nur an die eigene Seite. */
(function (root) {
  "use strict";
  var SCHWELLE = 80, MAXIMUM = 120, DAEMPFUNG = 0.5, RUHE = 30000;

  function istApp(w) {
    if (!w) return false;
    if (w.navigator && w.navigator.standalone === true) return true;
    return !!(w.matchMedia && w.matchMedia("(display-mode: standalone)").matches);
  }
  /* Strecke des Anzeigers aus dem Fingerweg: gedämpft, nie negativ, nach oben begrenzt */
  function strecke(dy) { return dy > 0 ? Math.min(dy * DAEMPFUNG, MAXIMUM) : 0; }
  function bereit(z) { return z >= SCHWELLE; }
  /* Beginnt der Zug senkrecht? Waagerechtes Wischen gehört der Seite. */
  function senkrecht(dx, dy) { return dy > 0 && Math.abs(dy) >= Math.abs(dx); }
  /* Gehört diese Stelle einer eigenen Geste? Felder, Regler, Diagramme, waagerecht scrollbare Flächen. */
  function eigeneGeste(el, w) {
    for (; el && el.nodeType === 1; el = el.parentNode) {
      if (el.matches && el.matches("input,textarea,select,svg,canvas,audio,video,[data-keinzug]")) return true;
      if (w && w.getComputedStyle) {
        var s = w.getComputedStyle(el);
        if (/(auto|scroll)/.test(s.overflowX) && el.scrollWidth > el.clientWidth + 1) return true;
        if (/(auto|scroll)/.test(s.overflowY) && el.scrollHeight > el.clientHeight + 1 && el.scrollTop > 0) return true;
      }
    }
    return false;
  }

  var api = { istApp: istApp, strecke: strecke, bereit: bereit, senkrecht: senkrecht, SCHWELLE: SCHWELLE };
  if (typeof module === "object" && module.exports) module.exports = api;
  if (!root.document || !istApp(root)) return;

  var doc = root.document, de = (doc.documentElement.lang || "de").indexOf("de") === 0;
  var stand = null, weg = 0, x0 = 0, y0 = null, z = 0, aktiv = false;

  var css = doc.createElement("link");
  css.rel = "stylesheet"; css.href = "/frisch.css";
  doc.head.appendChild(css);
  var knopf = doc.createElement("div");
  knopf.className = "frisch";
  knopf.setAttribute("role", "status");
  knopf.setAttribute("aria-live", "polite");
  knopf.innerHTML = '<span class="frisch-ring" aria-hidden="true"></span><span class="frisch-text"></span>';
  doc.body.appendChild(knopf);
  var text = knopf.querySelector(".frisch-text");
  var weniger = root.matchMedia && root.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function zeigen(px) {
    knopf.style.setProperty("--zug", px + "px");
    knopf.style.setProperty("--fuell", Math.min(px / SCHWELLE, 1) * 360 + "deg");
    knopf.classList.toggle("bereit", bereit(px));
    text.textContent = bereit(px) ? (de ? "Loslassen zum Aktualisieren" : "Release to refresh")
                                  : (de ? "Zum Aktualisieren ziehen" : "Pull to refresh");
  }
  function zurueck() { knopf.classList.remove("sichtbar", "bereit"); z = 0; aktiv = false; }

  doc.addEventListener("touchstart", function (e) {
    y0 = null; aktiv = false;
    if (root.scrollY > 0 || e.touches.length !== 1 || knopf.classList.contains("laedt")) return;
    if (eigeneGeste(e.target, root)) return;
    x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; z = 0;
  }, { passive: true });

  doc.addEventListener("touchmove", function (e) {
    if (y0 === null) return;
    var dx = e.touches[0].clientX - x0, dy = e.touches[0].clientY - y0;
    if (!aktiv) {
      if (Math.abs(dx) < 8 && Math.abs(dy) < 8) return;   /* erst die Richtung abwarten */
      if (!senkrecht(dx, dy)) { y0 = null; return; }       /* waagerecht oder nach oben: Sache der Seite */
      aktiv = true;
    }
    if (root.scrollY > 0 || e.touches.length !== 1) { y0 = null; zurueck(); return; }
    z = strecke(dy);
    knopf.classList.add("sichtbar");
    zeigen(z);
  }, { passive: true });

  function ende() {
    if (y0 === null) return;
    y0 = null;
    if (aktiv && bereit(z)) {
      knopf.classList.add("laedt");
      text.textContent = de ? "Wird aktualisiert …" : "Refreshing …";
      root.setTimeout(function () { root.location.reload(); }, weniger ? 0 : 250);
    } else zurueck();
  }
  doc.addEventListener("touchend", ende, { passive: true });
  doc.addEventListener("touchcancel", function () { y0 = null; zurueck(); }, { passive: true });

  /* Zurückkehren nach längerer Pause: neue Fassung? */
  function kennung() {
    return root.fetch(root.location.pathname, { method: "HEAD", cache: "no-store" }).then(function (r) {
      return r.ok ? (r.headers.get("etag") || r.headers.get("last-modified") || "") : null;
    }).catch(function () { return null; });
  }
  kennung().then(function (k) { stand = k; });
  doc.addEventListener("visibilitychange", function () {
    if (doc.hidden) { weg = Date.now(); return; }
    if (!weg || Date.now() - weg < RUHE) return;
    kennung().then(function (k) {
      if (k && stand && k !== stand) root.location.reload();
      else if (k) stand = k;
    });
  });
})(typeof window !== "undefined" ? window : {});
