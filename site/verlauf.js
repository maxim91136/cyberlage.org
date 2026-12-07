/* Verlaufs- und Monatsgrafiken (Pegel-Verlauf, Score-Verlauf, Angriffs-Verlauf, Monatsbalken) und kleine Helfer dazu.
   Aus app.js ausgelagert, nur verschoben; nutzt die Helfer aus window.CL und liest sie erst beim Aufruf. */
(function () {
  "use strict";
  window.CL = window.CL || {};
  var $ = function () { return window.CL.$.apply(null, arguments); };
  var pick = function () { return window.CL.pick.apply(null, arguments); };
  var el = function () { return window.CL.el.apply(null, arguments); };
  var txt = function () { return window.CL.txt.apply(null, arguments); };
  var datum = function () { return window.CL.datum.apply(null, arguments); };

  function monatKurz(id) {
    var M = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], i = M.indexOf((id || "").slice(5));
    return i < 0 ? (id || "").slice(5) : new Date(Date.UTC(2000, i, 1)).toLocaleDateString(window.I18N.locale, { timeZone: "UTC", month: "short" }).replace(".", "");
  }

  function zeichneVerlauf(v, sw) {
    var svg = $("verlauf"), NS = "http://www.w3.org/2000/svg";
    Array.prototype.slice.call(svg.childNodes).forEach(function (n) { if (n.nodeName !== "title") svg.removeChild(n); });
    if (!v.length) { $("verlauf-legende").textContent = txt("keine"); return; }
    var B = Math.max(300, Math.round(svg.getBoundingClientRect().width)) || 1000, H = B < 600 ? 190 : 220, L = 30, R = 74, T = 14, U = 28;
    svg.setAttribute("viewBox", "0 0 " + B + " " + H);
    var max = Math.max.apply(null, v.map(function (p) { return p.neu; }).concat([sw.hoch_ab || 0])) + 4;
    var y = function (n) { return T + (H - T - U) * (1 - n / max); };
    var w = (B - L - R) / v.length;
    var farbe = { niedrig: "#6fe0a0", erhoeht: "#e3b341", hoch: "#ff8a7a" };
    var mk = function (tag, a, txt) {
      var e = document.createElementNS(NS, tag);
      for (var k in a) e.setAttribute(k, a[k]);
      if (txt !== undefined) e.textContent = txt;
      svg.appendChild(e); return e;
    };
    [0, Math.round(max / 2), max].forEach(function (n) {
      mk("line", { x1: L, x2: B - R, y1: y(n), y2: y(n), stroke: "#1d262e" });
      mk("text", { x: L - 6, y: y(n) + 4, "text-anchor": "end", fill: "#8a99a6", "font-size": 12, "font-family": "ui-monospace,monospace" }, String(n));
    });
    v.forEach(function (p, i) {
      var t = mk("rect", { x: L + i * w + 1, y: y(p.neu), width: Math.max(w - 2, 1), height: y(0) - y(p.neu), fill: farbe[p.stufe] || "#8a99a6" });
      t.appendChild(document.createElementNS(NS, "title")).textContent = txt("v_tip", datum(p.stand), p.neu, p.stufe ? txt(p.stufe) : "");
    });
    [["erhoeht_ab", "erhöht ab", "#e3b341"], ["hoch_ab", "hoch ab", "#ff8a7a"]].forEach(function (c) {
      if (typeof sw[c[0]] !== "number") return;
      mk("line", { x1: L, x2: B - R + 2, y1: y(sw[c[0]]), y2: y(sw[c[0]]), stroke: c[2], "stroke-dasharray": "5 4" });
      mk("text", { x: B - R + 6, y: y(sw[c[0]]) + 4, "text-anchor": "start", fill: c[2], "font-size": 12, "font-family": "ui-monospace,monospace" }, txt(c[0] === "hoch_ab" ? "hoch" : "erhoeht") + " " + sw[c[0]]);
    });
    [0, Math.floor(v.length / 2), v.length - 1].forEach(function (i) {
      mk("text", { x: L + i * w + w / 2, y: H - 8, "text-anchor": i === 0 ? "start" : (i === v.length - 1 ? "end" : "middle"), fill: "#8a99a6", "font-size": 12, "font-family": "ui-monospace,monospace" }, datum(v[i].stand));
    });
    var zahlen = v.map(function (p) { return p.neu; });
    var s = $("verlauf-titel");
    s.textContent = txt("v_titel", datum(v[0].stand), datum(v[v.length - 1].stand), Math.min.apply(null, zahlen), Math.max.apply(null, zahlen), zahlen[zahlen.length - 1]);
    $("verlauf-legende").textContent = txt("v_leg", sw.basis_monate || 12);
  }

  function zeichneScoreVerlauf(sc) {
    var svg = $("rs-chart"), leg = $("rs-legende"), NS = "http://www.w3.org/2000/svg";
    if (!svg) return;
    svg.textContent = "";
    var v = sc && sc.reihe || [];
    if (!v.length && sc && sc.reihe_k) {
      var rk = sc.reihe_k, t0 = Date.parse(rk.start + "T00:00:00Z");
      v = rk.a.map(function (a, i) { var st = new Date(t0 + i * 86400000).toISOString().slice(0, 10), lv = rk.live[st]; return { stand: st, ausnutzung: a, n: rk.n[i], wert: lv ? lv[0] : null, signale: lv ? lv[1] : null }; });
    }
    if (!v.length) { leg.textContent = txt("keine"); return; }
    var B = Math.max(300, Math.round(svg.getBoundingClientRect().width)) || 1000, H = B < 600 ? 190 : 230, L = 30, R = B < 600 ? 16 : 118, T = 12, U = 28;
    svg.setAttribute("viewBox", "0 0 " + B + " " + H);
    var mk = function (tag, a, t) { var e = document.createElementNS(NS, tag); for (var k in a) e.setAttribute(k, a[k]); if (t !== undefined) e.textContent = t; svg.appendChild(e); return e; };
    var y = function (n) { return T + (H - T - U) * (1 - n / 100); };
    var x = function (i) { return v.length < 2 ? (L + B - R) / 2 : L + i * (B - L - R) / (v.length - 1); };
    var mono = { "font-size": 12, "font-family": "ui-monospace,monospace", fill: "#8a99a6" };
    var d_skala = window.CL.skala();
    var stf = d_skala && d_skala.stufen && d_skala.stufen.length > 1 ? d_skala.stufen : null;
    var grenzen = stf ? stf.slice(0, -1).map(function (z) { return z.bis; }) : [35, 50, 64, 80];
    [0, 100].forEach(function (n) { mk("line", { x1: L, x2: B - R, y1: y(n), y2: y(n), stroke: "#1d262e" }); });
    [0].concat(grenzen, [100]).forEach(function (n) { mk("text", Object.assign({ x: L - 6, y: y(n) + 4, "text-anchor": "end" }, mono), String(n)); });
    grenzen.forEach(function (n) { mk("line", { x1: L, x2: B - R, y1: y(n), y2: y(n), stroke: n === 50 ? "#263340" : "#1d262e", "stroke-dasharray": n === 50 ? "4 4" : "2 4" }); });
    // Namen der Stufen am rechten Rand, nur wo Platz ist (Desktop); am Handy stehen die Grenzzahlen links
    if (stf && R > 60) {
      var unten = 0;
      stf.forEach(function (z) {
        var oben = Math.min(z.bis, 100);
        mk("text", Object.assign({ x: B - R + 8, y: y((unten + oben) / 2) + 4, "text-anchor": "start" }, mono, { "font-size": 11 }), pick(z.name, z.name_en || z.name));
        unten = oben;
      });
    }
    // Linie 1: alle Bausteine mit Archiv, rückgerechnet
    mk("polyline", { points: v.map(function (p, i) { return x(i) + "," + y(p.ausnutzung); }).join(" "), fill: "none", stroke: "#5a8f74", "stroke-width": 1.6 });
    // Linie 2: voller Dreier-Pegel, erst ab dem Live-Start
    var live = []; v.forEach(function (p, i) { if (typeof p.wert === "number") live.push(i); });
    if (live.length) {
      var i0 = live[0];
      mk("line", { x1: x(i0), x2: x(i0), y1: T, y2: H - U, stroke: "#6fe0a0", "stroke-dasharray": "3 3", "stroke-opacity": .5 });
      if (live.length > 1) mk("polyline", { points: live.map(function (i) { return x(i) + "," + y(v[i].wert); }).join(" "), fill: "none", stroke: "#6fe0a0", "stroke-width": 2.6 });
      live.forEach(function (i) {
        var c = mk("circle", { cx: x(i), cy: y(v[i].wert), r: 3.2, fill: "#6fe0a0" });
        c.appendChild(document.createElementNS(NS, "title")).textContent = datum(v[i].stand) + ": " + v[i].wert + " (" + v[i].signale + "/" + sc.von_bausteine + pick(" Bausteine", " components") + ")";
      });
      var il = live[live.length - 1], lw = v[il].wert, la = v[il].ausnutzung;
      var kopf = mk("text", Object.assign({ x: B - R - 8, y: T + 10, "text-anchor": "end" }, mono, { stroke: "#0d1117", "stroke-width": 4, "paint-order": "stroke" }));
      var t1 = document.createElementNS(NS, "tspan"); t1.setAttribute("fill", "#6fe0a0"); t1.setAttribute("font-weight", "600"); t1.textContent = "● " + pick("heute ", "today ") + lw; kopf.appendChild(t1);
      var t2 = document.createElementNS(NS, "tspan"); t2.setAttribute("fill", "#8fbfa6"); t2.textContent = pick("  ·  Linie ", "  ·  line ") + la; kopf.appendChild(t2);
    }
    // Zeitachse: echte Kalenderdaten (1. Januar mit Jahreszahl, 1. Juli als Strich), nicht Drittel der Datenpunkte
    var letzt = v.length - 1, endX = x(letzt);
    for (var yr = +v[0].stand.slice(0, 4); yr <= +v[letzt].stand.slice(0, 4); yr++) {
      [["01-01", true], ["07-01", false]].forEach(function (m) {
        var tag = yr + "-" + m[0], k = -1;
        for (var q = 0; q < v.length; q++) { if (v[q].stand >= tag) { k = q; break; } }
        if (k < 0 || v[k].stand.slice(0, 7) !== tag.slice(0, 7) || k === letzt) return;
        mk("line", { x1: x(k), x2: x(k), y1: H - U, y2: H - U + 5, stroke: "#3a4650" });
        if (m[1] && endX - x(k) > (R > 60 ? 96 : 60)) mk("text", Object.assign({ x: x(k), y: H - 8, "text-anchor": x(k) < L + 20 ? "start" : "middle" }, mono), String(yr));
      });
    }
    mk("text", Object.assign({ x: endX, y: H - 8, "text-anchor": "end" }, mono), R > 60 ? datum(v[letzt].stand) : pick("heute", "today"));
    svg.setAttribute("role", "img"); svg.setAttribute("aria-label", pick("Verlauf des Dreier-Pegels, zuletzt " + (typeof sc.wert === "number" ? sc.wert : "–") + " von 100.", "Dreier Gauge over time, latest " + (typeof sc.wert === "number" ? sc.wert : "–") + " of 100."));
    var ak = v[v.length - 1].ausnutzung;
    // Der Text über den heutigen Pegel richtet sich nach der Zahl der gespeicherten Tage: erst ein Punkt, dann ein kurzes Stück, später eine Linie
    var tage = live.length, hz = typeof lw === "number" ? lw : "–", abw = typeof lw === "number" && lw !== ak, seit = datum(sc.live_seit);
    var heute_de = tage <= 1 ? "Der Punkt am Ende ist der Pegel von heute (" + hz + "). Die Daten dafür sind ganz neu: mit jedem Tag kommt ein Punkt dazu, bis daraus eine Linie wird."
      : tage < 30 ? "Das helle Stück am Ende ist der Pegel von heute (" + hz + "), gespeichert seit dem " + seit + " (" + tage + " Tage). Mit jedem Tag wird es länger."
      : "Die helle Linie am Ende ist der Pegel von heute (" + hz + "), gespeichert seit dem " + seit + ".";
    var heute_en = tage <= 1 ? "The dot at the end is today's gauge (" + hz + "). The data for it is brand new: one dot is added every day until it becomes a line."
      : tage < 30 ? "The bright stretch at the end is today's gauge (" + hz + "), stored since " + seit + " (" + tage + " days). It grows longer every day."
      : "The bright line at the end is today's gauge (" + hz + "), stored since " + seit + ".";
    leg.textContent = pick("Die Linie zeigt, wie der Pegel in den letzten 3 Jahren gewesen wäre, nach den heutigen Regeln aus echten Meldungen berechnet.\n" + heute_de + (abw ? "\nDer heutige Pegel weicht von der Linie (" + ak + ") ab, weil er auch die Einschätzungen von BSI und SANS enthält; die gibt es nur für heute." : ""),
      "The line shows what the gauge would have been over the last 3 years, calculated from real advisories using today's rules.\n" + heute_en + (abw ? "\nToday's gauge differs from the line (" + ak + ") because it also includes the assessments of BSI and SANS, which exist only for today." : ""));
  }

  function zeichneScope(sig) {
    var svg = $("rd-scope"); if (!svg) return;
    var NS = "http://www.w3.org/2000/svg", C = 200, R = 128, MAX = 2;
    var sv = function (tag, at, par) { var n = document.createElementNS(NS, tag); for (var k in at) n.setAttribute(k, at[k]); (par || svg).appendChild(n); return n; };
    svg.textContent = "";
    var t = sv("title", { id: "rd-scope-t" }); t.textContent = pick("Radar der Signale: je weiter außen, desto stärker der Ausschlag", "Signal radar: the further out, the stronger the reading");
    var defs = sv("defs", {}), g = sv("radialGradient", { id: "rd-sw", cx: "0", cy: "0", r: "1" }, defs);
    sv("stop", { offset: "0", "stop-color": "#3ddc84", "stop-opacity": "0" }, g); sv("stop", { offset: "1", "stop-color": "#3ddc84", "stop-opacity": ".28" }, g);
    [0.5, 1, 1.5, 2].forEach(function (f) { sv("circle", { cx: C, cy: C, r: R * f / MAX, "class": f === 1 ? "sc-ring sc-schw" : "sc-ring" }); });
    var n = sig.length, pos = function (i, f) { var w = -Math.PI / 2 + i * 2 * Math.PI / n; return [C + Math.cos(w) * R * f / MAX, C + Math.sin(w) * R * f / MAX, w]; };
    sig.forEach(function (s, i) { var p = pos(i, MAX); sv("line", { x1: C, y1: C, x2: p[0], y2: p[1], "class": "sc-ax" }); });
    var sw = sv("g", { "class": "sc-sweep" });
    sv("path", { d: "M" + C + " " + C + " L" + C + " " + (C - R) + " A" + R + " " + R + " 0 0 0 " + (C - R * Math.sin(Math.PI / 4)) + " " + (C - R * Math.cos(Math.PI / 4)) + " Z", fill: "url(#rd-sw)" }, sw);
    sv("line", { x1: C, y1: C, x2: C, y2: C - R, "class": "sc-arm" }, sw);
    var pts = [];
    sig.forEach(function (s, i) { if (typeof s.ausschlag === "number") { var p = pos(i, Math.min(s.ausschlag, MAX)); pts.push(p[0].toFixed(1) + "," + p[1].toFixed(1)); } });
    if (pts.length > 2) sv("polygon", { points: pts.join(" "), "class": "sc-poly" });
    sig.forEach(function (s, i) {
      var l = pos(i, MAX + 0.34), nm = pick(s.name, s.name_en).split(" (")[0], dp = s.name_en === "Dreier Gauge"; if (dp && window.DP) nm += " · " + window.DP;
      var tx = sv("text", { x: l[0], y: l[1], "class": "sc-lab" + (dp ? " dp" : ""), "text-anchor": Math.abs(Math.cos(l[2])) < 0.3 ? "middle" : (Math.cos(l[2]) > 0 ? "start" : "end"), "dominant-baseline": "middle" });
      tx.textContent = nm;
      if (typeof s.ausschlag === "number") {
        var p = pos(i, Math.min(s.ausschlag, MAX));
        if (dp) sv("circle", { cx: p[0], cy: p[1], r: 13, "class": "sc-dpring" });
        sv("circle", { cx: p[0], cy: p[1], r: dp ? 8 : 6, "class": "sc-blip " + (s.erhoeht ? "an" : "aus") + (s.art === "eigen" ? " eigen" : "") });
      } else {
        var q = pos(i, 0.25); sv("circle", { cx: q[0], cy: q[1], r: 5, "class": "sc-blip kn" });
      }
    });
    var sl = sv("text", { x: C - (R / 2 + 6) * 0.383, y: C - (R / 2 + 6) * 0.924, "class": "sc-tx", "text-anchor": "end" }); sl.textContent = pick("Schwelle", "threshold");
  }

  // ---------- Patches ----------
  function monatName(id) {
    var m = /^(\d{4})-(\w{3})$/.exec(id || ""), M = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], i = m ? M.indexOf(m[2]) : -1;
    return i < 0 ? (id || "") : new Date(Date.UTC(+m[1], i, 1)).toLocaleDateString(window.I18N.locale, { timeZone: "UTC", month: "long", year: "numeric" });
  }
  function kpi(wert, label, klasse) {
    var k = el("div", "pk" + (klasse ? " " + klasse : "")); k.appendChild(el("b", "mono", String(wert))); k.appendChild(el("span", "", label)); return k;
  }
  function zeichneMonate(host, monate) {
    var NS = "http://www.w3.org/2000/svg", B = 600, H = 130, L = 8, U = 26, T = 14, mx = Math.max.apply(null, monate.map(function (m) { return m.cves; })) || 1;
    var svg = document.createElementNS(NS, "svg"); svg.setAttribute("viewBox", "0 0 " + B + " " + H); svg.setAttribute("class", "p-chart"); svg.setAttribute("role", "img");
    var t = document.createElementNS(NS, "title"); t.textContent = pick("CVEs je Patch Day, ohne Chromium und Azure Linux", "CVEs per patch day, excluding Chromium and Azure Linux"); svg.appendChild(t);
    var w = (B - 2 * L) / monate.length;
    monate.forEach(function (m, i) {
      var h = (H - U - T) * m.cves / mx, x = L + i * w + w * 0.15, y = H - U - h;
      var r = document.createElementNS(NS, "rect"); r.setAttribute("x", x); r.setAttribute("y", y); r.setAttribute("width", w * 0.7); r.setAttribute("height", Math.max(h, 1));
      r.setAttribute("fill", m.ausgenutzt > 0 ? "#e3b341" : "#3a6b52"); svg.appendChild(r);
      var tt = document.createElementNS(NS, "title"); tt.textContent = monatName(m.id) + ": " + m.cves + " CVEs, " + m.ausgenutzt + pick(" ausgenutzt", " exploited"); r.appendChild(tt);
      [["" + m.cves, y - 3, "#dfe6ec"], [monatKurz(m.id) + (i === 0 || m.id.slice(5) === "Jan" ? " '" + m.id.slice(2, 4) : ""), H - 8, "#8a99a6"]].forEach(function (tx) {
        var te = document.createElementNS(NS, "text"); te.setAttribute("x", x + w * 0.35); te.setAttribute("y", tx[1]); te.setAttribute("text-anchor", "middle");
        te.setAttribute("fill", tx[2]); te.setAttribute("font-size", 10); te.setAttribute("font-family", "ui-monospace,monospace"); te.textContent = tx[0]; svg.appendChild(te);
      });
    });
    host.appendChild(svg);
  }

  Object.assign(window.CL, { monatKurz: monatKurz, monatName: monatName, kpi: kpi, zeichneVerlauf: zeichneVerlauf, zeichneScoreVerlauf: zeichneScoreVerlauf,
    zeichneScope: zeichneScope, zeichneMonate: zeichneMonate });
})();
