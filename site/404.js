/* 404-Seite: beantwortet „Cyberlage = Cyberplage?“ mit der heutigen Stufe des Dreier-Pegels.
   Ohne Daten bleibt der feste Text stehen: lieber eine Lücke als eine Schätzung. */
(function () {
  var ANTWORT = {
    ruhig: "Nein. Heute ist es ruhig.",
    unauffaellig: "Kaum. Heute ist es unauffällig.",
    angespannt: "Sie zwickt schon. Heute ist es angespannt.",
    hoch: "Ja. Heute steht der Pegel auf „hoch“.",
    ausserordentlich: "Heute ist es ernst: Stufe „außergewöhnlich“."
  };
  fetch("/data/lage.json").then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); }).then(function (d) {
    var p = d && d.pegel, st = p && p.stufe, text = st && ANTWORT[st.ampel];
    if (!text || typeof p.wert !== "number" || !/^\d{4}-\d{2}-\d{2}$/.test(String(d.stand))) return;
    var t = d.stand.split("-");
    document.getElementById("nf-a").textContent = text;
    document.getElementById("nf-s").textContent = "Dreier-Pegel " + p.wert + " von 100, Stand " + t[2] + "." + t[1] + "." + t[0] + ". Warum, steht auf der Startseite.";
    document.getElementById("nf-frage").hidden = false;
    document.getElementById("nf-ohne").hidden = true;
  }).catch(function () { });
})();
