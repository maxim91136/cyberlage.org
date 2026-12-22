(function () {
  "use strict";
  /* Skins (Menü /skins): Alarm mit zwei Stufen (1 = dezent, 2 = kräftig auf der ganzen Seite), Drive; Matrix steckt in matrix.js.
     Gespeichert: modus = "alarm" | "alarm2" | "normal", skin = Name aus SKINS oder "klar". */
  var R = document.documentElement, stufe = 0;
  try { var v = localStorage.getItem("modus"); stufe = v === "alarm2" ? 2 : v === "alarm" ? 1 : 0; } catch (e) { }
  /* Kein Vorab-Bild: Die Seite wird erst gezeigt, wenn app.js sie fertig gezeichnet hat (sonst springt sie beim Laden).
     Ohne JavaScript greift das nicht; nach 3 Sekunden wird sie in jedem Fall gezeigt. */
  R.classList.add("lade");
  window.__bereit = function () { R.classList.remove("lade"); };
  setTimeout(window.__bereit, 3000);
  /* Tagesdaten schon jetzt anfordern, während HTML und Skripte noch laden; app.js wartet auf dieselbe Antwort.
     Ein Fehler wird dort behandelt, hier nur still gehalten. */
  if (window.fetch) { window.__lage = fetch("/data/lage.json", { cache: "no-cache" }); window.__lage.catch(function () { }); }
  /* Skins aus skins.css: gespeichert als skin=NAME; ?skin=NAME gilt für den Aufruf. Früh gesetzt, damit nichts springt.
     Klassen: skin und skin-NAME, helle Skins zusätzlich skin-hell. */
  var SKINS = ["drive", "papier", "kontrast", "seismograph", "bernstein", "bauplan", "lagezentrum", "8bit"], HELL = ["papier", "seismograph"], skin = "klar";
  try { skin = localStorage.getItem("skin") || "klar"; } catch (e) { }
  var qs = /[?&]skin=([a-z0-9]+)/.exec(location.search); if (qs) skin = qs[1];
  if (SKINS.indexOf(skin) < 0) skin = "klar";
  function skinKlassen(n) {
    SKINS.forEach(function (s) { R.classList.toggle("skin-" + s, s === n); });
    R.classList.toggle("skin", n !== "klar"); R.classList.toggle("skin-hell", HELL.indexOf(n) >= 0);
    var tc = document.querySelector('meta[name="theme-color"]'); if (tc) tc.setAttribute("content", HELL.indexOf(n) >= 0 ? "#f7f7f4" : "#06090b");
  }
  skinKlassen(skin);
  if (stufe > 0) R.classList.add("alarm");
  if (stufe === 2) R.classList.add("alarm2");
  /* Umschalten nur noch über das Menü /skins (skins.js). */
  window.__skin = {
    alarm: function () { return stufe; },
    name: function () { return skin; },
    setzeAlarm: function (s) {
      stufe = s; R.classList.toggle("alarm", s > 0); R.classList.toggle("alarm2", s === 2);
      try { localStorage.setItem("modus", s === 2 ? "alarm2" : s === 1 ? "alarm" : "normal"); } catch (e) { }
    },
    setze: function (n) {
      skin = SKINS.indexOf(n) >= 0 ? n : "klar"; skinKlassen(skin);
      try { localStorage.setItem("skin", skin); } catch (e) { }
    }
  };
})();
