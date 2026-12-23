/* Matrix-Modus: reine Optik, standardmäßig aus. Gewählt im Menü /skins (skins.js) mit zwei Stufen:
   Stufe 1 (dezent: Überschrift entschlüsselt sich, blasser Regen im Kopf),
   Stufe 2 (kräftiger: zusätzlich blasser Regen über die ganze Seite, Flimmern auch auf Zwischenüberschriften).
   Auf Unterseiten (Berichte, Links) gilt die gewählte Stufe ohne eigenen Schalter.
   Modul: Zum Entfernen die Zeilen <!--matrix--> in site/index.html und pipeline/berichtseiten.py löschen (dann sind matrix.js und matrix.css ohne Wirkung).
   Hält sich an prefers-reduced-motion (dann keine Bewegung), pausiert bei verstecktem Reiter und außerhalb des Bildes.
   Keine Daten, keine Netzwerkzugriffe. Schreibt nur "matrix" in localStorage. ?matrix=0/1/2 gilt für den Aufruf. */
(function () {
  "use strict";
  var GL = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉ0123456789", R = document.documentElement, an = false, stufe = 0;
  try { var g = localStorage.getItem("matrix"); stufe = g === "2" ? 2 : (g === "1" || g === "an") ? 1 : 0; } catch (e) { }
  var q = /[?&]matrix=([012])/.exec(location.search); if (q) stufe = +q[1];
  an = stufe > 0;
  var ruhe = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var zu = function () { return GL.charAt(Math.floor(Math.random() * GL.length)); };
  var kopf = null, voll = null, flimmer = null, titel = null, sichtbar = true;

  /* Überschriften: entschlüsseln sich von links nach rechts, danach selten ein kurzes Flimmern einzelner Zeichen (kein Blitzen der Fläche). */
  function textknoten(h) {
    var w = [], n;
    if (!h) return w;
    var tw = document.createTreeWalker(h, NodeFilter.SHOW_TEXT);
    while ((n = tw.nextNode())) if (n.data.trim()) w.push({ k: n, ori: n.data });
    return w;
  }
  function mische(t, fest, anzahl) {
    t.forEach(function (e) {
      if (e.k.data !== (e.gesetzt || e.ori)) return;      /* Text wurde inzwischen ersetzt (Sprachwechsel): nichts anfassen */
      var s = "", i, hit = {};
      if (anzahl) for (i = 0; i < anzahl; i++) hit[Math.floor(Math.random() * e.ori.length)] = 1;
      for (i = 0; i < e.ori.length; i++) {
        var c = e.ori.charAt(i);
        s += (c === " " || (fest !== null && i < fest && !anzahl) || (anzahl && !hit[i])) ? c : zu();
      }
      e.k.data = e.gesetzt = s;
    });
  }
  function zurueck(t) { t.forEach(function (e) { if (e.k.data === (e.gesetzt || e.ori)) e.k.data = e.ori; e.gesetzt = null; }); }
  function entschluesseln() {
    if (ruhe) return;
    var t = textknoten(document.querySelector("main h1")); if (!t.length) return; titel = t;
    var t0 = Date.now(), tick = setInterval(function () {
      var z = Math.floor((Date.now() - t0) / 22);
      if (z >= 70 || !an) { clearInterval(tick); zurueck(t); return; }
      mische(t, z, 0);
    }, 40);
  }
  function imBild(h) { var r = h.getBoundingClientRect(); return r.bottom > 0 && r.top < window.innerHeight; }
  function glitchPlanen() {
    clearTimeout(flimmer);
    if (!an || ruhe) return;
    flimmer = setTimeout(function () {
      if (an && !document.hidden) {
        var ziele = [].slice.call(document.querySelectorAll(stufe === 2 ? "main h1, main h2" : "main h1")).filter(imBild);
        if (ziele.length) {
          var t = textknoten(ziele[Math.floor(Math.random() * ziele.length)]); mische(t, null, stufe === 2 ? 4 : 3);
          setTimeout(function () { zurueck(t); }, 160);
        }
      }
      glitchPlanen();
    }, stufe === 2 ? 5000 + Math.random() * 7000 : 20000 + Math.random() * 25000);
  }

  /* Regen: blass, Farbe folgt --green (im Alarm-Modus rot). "kopf" nur im Kopfbereich oben, "voll" (nur Stufe 2) fest über die ganze Seite hinter dem Inhalt. */
  function neu(cls, host, fest) {
    var cv = document.createElement("canvas"); cv.className = cls; cv.setAttribute("aria-hidden", "true");
    if (fest) document.body.insertBefore(cv, document.body.firstChild); else host.insertBefore(cv, host.firstChild);
    var o = { cv: cv, cx: cv.getContext("2d"), host: host, fest: fest, sp: [], timer: null, abst: 18 };
    if (window.IntersectionObserver && !fest) new IntersectionObserver(function (es) { o.sicht = es[0].isIntersecting; }).observe(host);
    o.sicht = true;
    window.addEventListener("resize", function () { if (o.timer) groesse(o); });
    return o;
  }
  function groesse(o) {
    var w = o.fest ? window.innerWidth : o.host.clientWidth, h = o.fest ? window.innerHeight : o.host.clientHeight, i;
    o.cv.width = w; o.cv.height = h; o.cx.font = "13px ui-monospace,Menlo,Consolas,monospace";
    o.abst = o.fest ? 26 : (stufe === 2 ? 12 : 18);
    o.sp = []; for (i = 0; i < Math.ceil(w / o.abst); i++) o.sp.push(Math.random() * -30);
  }
  function zeichne(o) {
    if (!o.sicht || document.hidden) return;
    var h = o.cv.height, cx = o.cx, jetzt = Date.now();
    if (!o.farbeBis || jetzt > o.farbeBis) { o.farbe = getComputedStyle(R).getPropertyValue("--green").trim() || "#6fe0a0"; o.farbeBis = jetzt + 1500; }  // Farbe nur gelegentlich lesen: getComputedStyle bei jedem Bild erzwingt eine Stilberechnung
    var farbe = o.farbe;
    cx.globalCompositeOperation = "destination-out"; cx.fillStyle = o.fest ? "rgba(0,0,0,.1)" : "rgba(0,0,0,.16)"; cx.fillRect(0, 0, o.cv.width, h);
    cx.globalCompositeOperation = "source-over"; cx.fillStyle = farbe;
    for (var i = 0; i < o.sp.length; i++) {
      cx.fillText(zu(), i * o.abst + 2, o.sp[i] * 15);
      if (o.sp[i] * 15 > h && Math.random() > (o.fest ? .985 : .96)) o.sp[i] = Math.random() * -(o.fest ? 30 : 8); else o.sp[i] += o.fest ? .6 : (stufe === 2 ? .8 : .5);
    }
  }
  function starte(o, ms) { groesse(o); clearInterval(o.timer); o.timer = setInterval(function () { zeichne(o); }, ms); }
  function stoppe(o) { if (!o) return; clearInterval(o.timer); o.timer = null; o.cx.clearRect(0, 0, o.cv.width, o.cv.height); }
  function regen() {
    if (ruhe) return;
    var m = document.querySelector("header.kopfzeile .marke, .mz .marke, header.marke, header.kopf");
    if (m) { if (!kopf) kopf = neu("matrix-regen", m, false); starte(kopf, stufe === 2 ? 55 : 70); }
    if (stufe === 2) { if (!voll) voll = neu("matrix-voll", document.body, true); starte(voll, 80); } else stoppe(voll);
  }

  function setze(neuStufe, speichern) {
    stufe = neuStufe; an = neuStufe > 0; R.classList.toggle("matrix", an); R.classList.toggle("matrix2", neuStufe === 2);
    if (speichern) { try { localStorage.setItem("matrix", an ? String(neuStufe) : "aus"); } catch (e) { } }
    if (an) { regen(); glitchPlanen(); } else { stoppe(kopf); stoppe(voll); clearTimeout(flimmer); if (titel) zurueck(titel); }
  }
  window.__matrix = { stufe: function () { return stufe; }, setze: function (n) { var war = stufe; setze(n, true); if (n > 0 && (war === 0 || !titel)) entschluesseln(); } };
  document.addEventListener("DOMContentLoaded", function () { setze(stufe, false); if (an) entschluesseln(); });
})();

/* Zahlen in Festbreitenschrift: Komma und Punkt bekommen dort eine volle Zeichenzelle, „74 , 5“ sieht auseinandergerissen aus.
   Das Trennzeichen zwischen zwei Ziffern (und der Schlusspunkt eines Datums) wird deshalb enger gesetzt (.dz in matrix.css). Der Text selbst bleibt unverändert. */
(function () {
  "use strict";
  var ZAHL = /\d[.,](?=\d)/;
  function passt(n) {
    var e = n.parentNode;
    return !!e && ZAHL.test(n.data) && !e.closest("script,style,code,pre,textarea,title,z-n,.dz") && /mono|Menlo|Consolas|Courier/i.test(getComputedStyle(e).fontFamily);
  }
  function setze(n) {
    var e = n.parentNode; if (!e) return;
    var svg = !!e.ownerSVGElement, teile = n.data.split(/((?<=\d)[.,](?=\d)|(?<=\d\.\d\d?)\.(?!\w))/), neu = document.createDocumentFragment();
    teile.forEach(function (t, i) {
      if (!t) return;
      var trenner = i % 2 === 1, nach = i > 0 && !trenner;
      if (!trenner && !(svg && nach)) { neu.appendChild(document.createTextNode(t)); return; }
      var s = svg ? document.createElementNS(e.namespaceURI, "tspan") : document.createElement("z-d");
      s.setAttribute("class", "dz"); s.textContent = t;
      if (svg) s.setAttribute("dx", "-0.14em");   // im SVG wirken keine Ränder: Zeichen und Rest je ein Stück heranrücken
      neu.appendChild(s);
    });
    // Eine Hülle um alle Teile: in Flex- oder Raster-Zellen würde sonst jedes Stück ein eigenes Feld und die Zahl zerreißt.
    // Eigene Elementnamen, damit keine span-Regel der Seite hineingreift.
    if (!svg) { var huelle = document.createElement("z-n"); huelle.appendChild(neu); neu = huelle; }
    e.replaceChild(neu, n);
  }
  function sammle(w, alle) {
    if (w.nodeType === 3) { if (ZAHL.test(w.data)) alle.push(w); return; }
    if (w.nodeType !== 1) return;
    var g = document.createTreeWalker(w, NodeFilter.SHOW_TEXT), n;
    while ((n = g.nextNode())) if (ZAHL.test(n.data)) alle.push(n);
  }
  // Erst alle Schriften lesen, dann alle Zahlen schreiben: im Wechsel müsste der Browser den Stil nach jeder Zahl neu berechnen
  function alleSetzen(alle) { Array.from(new Set(alle)).filter(passt).forEach(setze); }
  function start() {
    var alle = []; sammle(document.body, alle); alleSetzen(alle);
    new MutationObserver(function (liste) {
      var neu = [];
      liste.forEach(function (m) { if (m.type === "characterData") sammle(m.target, neu); else m.addedNodes.forEach(function (k) { sammle(k, neu); }); });
      alleSetzen(neu);
    }).observe(document.body, { childList: true, subtree: true, characterData: true });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
