/* Blue Team / Red Team: schaltet die Startseite zwischen Verteidiger- und Angreifersicht um.
   Der Zustand steht nur in der Adresse (?team=red), damit man die Red-Ansicht teilen kann. Nichts wird gespeichert, keine Cookies. */
(function () {
  "use strict";
  var ROT = /(^|[?&])team=red(&|$)/;
  if (ROT.test(location.search.slice(1))) document.documentElement.classList.add("team-rot");
  function setze(rot, merken) {
    document.documentElement.classList.toggle("team-rot", rot);
    var sek = document.getElementById("rot");
    if (sek) sek.hidden = !rot;
    var pl = document.querySelectorAll(".pl[data-team]");
    for (var i = 0; i < pl.length; i++) {
      pl[i].setAttribute("aria-pressed", String((pl[i].getAttribute("data-team") === "rot") === rot));
    }
    if (merken) history.pushState(null, "", location.pathname + (rot ? "?team=red" : ""));
  }
  function los() {
    setze(ROT.test(location.search.slice(1)), false);
    document.addEventListener("click", function (e) {
      var a = e.target && e.target.closest ? e.target.closest(".pl[data-team]") : null;
      if (!a) return;
      setze(a.getAttribute("data-team") === "rot", true);
      window.scrollTo(0, 0);
    });
    window.addEventListener("popstate", function () { setze(ROT.test(location.search.slice(1)), false); });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", los); else los();
})();
