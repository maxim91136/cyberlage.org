(function () {
  "use strict";
  /* Skins (Menü /skins): Alarm mit zwei Stufen (1 = dezent, 2 = kräftig auf der ganzen Seite), Drive; Matrix steckt in matrix.js.
     Gespeichert: modus = "alarm" | "alarm2" | "normal", skin = "drive" | "klar". */
  var R = document.documentElement, stufe = 0;
  try { var v = localStorage.getItem("modus"); stufe = v === "alarm2" ? 2 : v === "alarm" ? 1 : 0; } catch (e) { }
  /* Kein Vorab-Bild: Die Seite wird erst gezeigt, wenn app.js sie fertig gezeichnet hat (sonst springt sie beim Laden).
     Ohne JavaScript greift das nicht; nach 3 Sekunden wird sie in jedem Fall gezeigt. */
  R.classList.add("lade");
  window.__bereit = function () { R.classList.remove("lade"); };
  setTimeout(window.__bereit, 3000);
  /* Skin „Drive“ (Neon-Horizont, drive.css): gespeichert als skin=drive; ?skin=drive|klar gilt für den Aufruf. Früh gesetzt, damit nichts springt. */
  var drive = false;
  try { drive = localStorage.getItem("skin") === "drive"; } catch (e) { }
  var qs = /[?&]skin=(drive|klar)/.exec(location.search); if (qs) drive = qs[1] === "drive";
  if (drive) R.classList.add("drive");
  if (stufe > 0) R.classList.add("alarm");
  if (stufe === 2) R.classList.add("alarm2");
  /* Umschalten nur noch über das Menü /skins (skins.js). */
  window.__skin = {
    alarm: function () { return stufe; },
    drive: function () { return R.classList.contains("drive"); },
    setzeAlarm: function (s) {
      stufe = s; R.classList.toggle("alarm", s > 0); R.classList.toggle("alarm2", s === 2);
      try { localStorage.setItem("modus", s === 2 ? "alarm2" : s === 1 ? "alarm" : "normal"); } catch (e) { }
    },
    setzeDrive: function (an) {
      R.classList.toggle("drive", an);
      try { localStorage.setItem("skin", an ? "drive" : "klar"); } catch (e) { }
    }
  };
})();
