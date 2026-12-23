/* Abgleich der eigenen Produktliste mit dem CISA-KEV, der Rangliste und den Support-Enden.
   Alles läuft im Browser: Geladen wird nur /data/abgleich.json. Die eingegebene Liste wird nirgends gesendet oder gespeichert.
   Verglichen werden Namen nach festen Regeln (RULES.md, Abschnitt Abgleich), keine Versionen. */
(function (root) {
  "use strict";
  var MAX_ZEILEN = 2000, MAX_KARTEN = 100, TAG_MS = 86400000;
  // Wörter, die allein kein Produkt bezeichnen
  var ALLGEMEIN = wortliste("and und for für the of with mit software system systems series product products multiple appliance appliances device devices server client platform suite solution solutions edition editions enterprise community standard manager management service services plus application applications web core framework kernel desktop reader secure advanced gateway firewall firewalls router routers switch switches os data center cloud security network networks code open source mobile control web-based tool tools agent pro business small box library viewer access controller domain point email");
  // Echte Produktnamen, die auch in fremden Zeilen vorkommen („Zoom für Windows“): zählen ohne Hersteller nur am Zeilenanfang
  var MEHRDEUTIG = wortliste("windows office exchange outlook word excel edge defender teams chrome safari linux android java ios internet explorer docker");
  var FIRMA = wortliste("inc corp corporation gmbh ltd llc ag foundation technologies technology networks systems software group company communications");
  var WEITERE_NAMEN = { "vmware": ["broadcom"], "trend micro": ["trendmicro"], "microsoft": ["ms"], "progress": ["telerik"], "mikrotik": ["mikrotīk"], "red hat": ["redhat"], "f5": ["big ip"], "palo alto networks": ["palo alto"], "hewlett packard (hp)": ["hp"], "hewlett packard enterprise (hpe)": ["hpe"], "zoho": ["manageengine"] };

  // Gängige Namen, die der Katalog anders schreibt: Chrome steht dort meist als „Chromium V8“, FortiGate-Geräte laufen mit FortiOS
  var WEITERE_PRODUKTE = [["Google", /^Chrom(e|ium)\b/, "chrome"], ["Fortinet", /FortiOS/, "fortigate"], ["Apache", /^Log4j/, "log4j"], ["SonicWall", /SMA100/, "sma"], ["Apple", /\biOS\b/, "iphone"], ["Apple", /iPadOS/, "ipad"],
    ["Android", /^(?!Pixel)/, "android"], ["WordPress", /\bCore$/i, "wordpress"], ["Drupal", /\bcore$/i, "drupal"], ["Docker", /^Desktop/, "docker"],
    ["Oracle", /^Java/, "java"], ["Oracle", /^Java/, "jdk"], ["Oracle", /^Java/, "jre"], ["Palo Alto Networks", /^PAN-OS/, "pa"], ["QNAP", /\(NAS\)/, "ts"], ["Synology", /DiskStation/, "nas"], ["Synology", /DiskStation/, "ds"]];
  var NUR_MIT_FIRMA = wortliste("nas ts ds pa sma");   // Kürzel, die ohne Hersteller zu viel bedeuten können
  // Kurzformen und alte Namen aus Inventarlisten; verglichen wird mit der Schreibweise rechts. Jede Regel sieht die Zeile klein und mit Leerzeichen an beiden Enden.
  var KURZFORMEN = [
    [/ (?:ws|w2k|win2k)(?:20)?(\d\d) ?(r2)? /, function (_, j, r2) { return " windows server 20" + j + " " + (r2 ? r2 + " " : ""); }],
    [/ win ?(?=xp |\d)/, " windows "], [/ win /, " windows "], [/ wsus /, " microsoft windows server update service "], [/ srv /, " server "], [/^ server (?=20\d\d )/, " windows server "],
    [/ ms ?sql(?: server)? /, " microsoft sql server "], [/ (?:[om]365|(?:office|microsoft) ?365) /, " microsoft office 365 "], [/ adfs /, " active directory federation services "],
    [/ esx /, " esxi "], [/ vcsa /, " vcenter "], [/ vsphere(?: hypervisor)? /, " vmware esxi vcenter "], [/ (?:xenapp|xendesktop) /, " citrix virtual apps and desktops "],
    [/ paloalto /, " palo alto "], [/ panos /, " pan os "], [/ pa (?=\d{3,4} )/, " palo alto pa "], [/ (?:forti|fgt|fg) (?=\d{2,4}[a-g] )/, " fortigate "],
    [/ (?:tz|nsa) ?\d{3,4}w? /, " sonicwall sonicos "], [/ (?:catalyst|isr) /, " cisco ios "], [/ nexus /, " cisco nx os "],
    [/ (?:apache ?2|httpd) /, " apache http server "], [/^ apache(?= [\d.]+ | $)/, " apache http server"], [/ veeam b r /, " veeam backup replication "], [/ ff /, " firefox "],
    [/ (?:rhel|red ?hat(?= \d)) /, " red hat enterprise linux "], [/ sles /, " suse linux enterprise server "], [/( suse .*\d\d) sp(\d) /, "$1.$2 "], [/ (?:macbook(?: air| pro)?|imac|mac ?mini|mac studio) /, " apple macos "], [/ ds\d{3,4}\+? /, " synology nas "], [/ safari /, " apple safari "], [/ 7zip /, " 7 zip "]
  ];
  // Linux-Distributionen stehen im Katalog nicht selbst, ihr Kern schon
  var DISTRIBUTION = / (?:ubuntu|debian|centos|suse|opensuse|fedora|rocky|almalinux|alma|proxmox|kali|raspbian|(?:oracle|amazon|enterprise) linux|linux mint) |^ linux /;
  var SAMMEL = /^(multiple\b.*|microsoft|apache)$/i;   // Einträge, die kein einzelnes Produkt nennen

  function wortliste(t) { var m = {}; t.split(" ").forEach(function (w) { m[w] = 1; }); return m; }
  function worte(t) {
    return String(t).normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9.+]+/g, " ").split(" ")
      .map(function (w) { return w.replace(/^\.+(?!net)|\.+$/g, ""); }).filter(Boolean);
  }
  // „Outlook für Android“, „Receiver for Windows“: das Betriebssystem dahinter ist nicht das Produkt
  function ohnePlattform(t) { return String(t).replace(/\s(für|for|on|auf)\s+(windows|android|ios|mac|macos|linux)\b/gi, " "); }
  function hat(zeile, w) { return zeile.indexOf(w) >= 0; }
  /* Kommt die Wortfolge zusammenhängend vor? Gibt die Stelle zurück, sonst -1. */
  function folge(zeile, teil) {
    for (var i = 0; teil.length && i + teil.length <= zeile.length; i++) if (teil.every(function (w, k) { return zeile[i + k] === w; })) return i;
    return -1;
  }

  /* Kurzformen ausschreiben, „Windows11“ und „Solar Winds“ an die Schreibweise des Katalogs angleichen */
  function normiere(text, schatz) {
    var t = " " + worte(ohnePlattform(text)).join(" ") + " ";
    KURZFORMEN.forEach(function (r) { t = t.replace(r[0], r[1]); });
    if (DISTRIBUTION.test(t)) t += "linux kernel ";
    var w = [];
    t.trim().split(/\s+/).forEach(function (x) {
      var m = !schatz[x] && /^([a-z]{3,})(\d.*)$/.exec(x), davor = w[w.length - 1];
      if (m && schatz[m[1]]) w.push(m[1], m[2]);
      else if (davor && schatz[davor + x] && (!schatz[x] || (davor + x).length >= 8)) w[w.length - 1] = davor + x;
      else if (x) w.push(x);
    });
    return w;
  }
  /* Höchstens ein Tippfehler: ein Buchstabe falsch, zu viel, zu wenig oder zwei vertauscht */
  function fastGleich(a, b) {
    if (Math.abs(a.length - b.length) > 1 || a === b) return false;
    var i = 0, k = 0;
    while (i < a.length && a[i] === b[i]) i++;
    while (k < Math.min(a.length, b.length) - i && a[a.length - 1 - k] === b[b.length - 1 - k]) k++;
    var x = a.slice(i, a.length - k), y = b.slice(i, b.length - k);
    return x.length < 2 && y.length < 2 || x.length === 2 && y.length === 2 && x[0] === y[1] && x[1] === y[0];
  }
  function berichtige(w, basis) {
    var neu = w.map(function (x) {
      if (x.length < 6 || /\d/.test(x) || basis.schatz[x]) return x;
      return basis.lang.filter(function (v) { return fastGleich(x, v); })[0] || x;
    });
    return neu.join(" ") === w.join(" ") ? null : neu;
  }

  /* Datei einmal aufbereiten: je Hersteller die Schreibweisen, je Produkt die einzelnen Namen */
  function vorbereiten(daten) {
    var hersteller = {};
    daten.produkte.forEach(function (p) {
      var h = hersteller[p.h] || (hersteller[p.h] = { name: p.h, namen: herstellerNamen(p.h), produkte: [] });
      h.produkte.push({ d: p, sammel: SAMMEL.test(p.p), namen: produktNamen(p.p, h.namen).concat(WEITERE_PRODUKTE.filter(function (w) { return w[0] === p.h && w[1].test(p.p); }).map(function (w) { return { alle: [w[2]], kern: [w[2]] }; })) });
    });
    var liste = Object.keys(hersteller).map(function (k) { return hersteller[k]; }), schatz = Object.create(null);   // Wort → Hersteller, bei denen es vorkommt
    liste.forEach(function (h) {
      h.namen.concat.apply([], h.produkte.map(function (p) { return p.namen.map(function (n) { return n.alle; }); }).concat([h.namen])).forEach(function (n) { n.forEach(function (w) { var v = schatz[w] = schatz[w] || []; if (v.indexOf(h) < 0) v.push(h); }); });
    });
    var lang = Object.keys(schatz).filter(function (w) { return w.length >= 6 && !ALLGEMEIN[w] && !/\d/.test(w); });
    return { liste: liste, schatz: schatz, lang: lang, enden: daten.enden || [], stand: daten.stand, gesamt: daten.gesamt };
  }
  function herstellerNamen(h) {
    var w = worte(h), kurz = w.filter(function (x) { return !FIRMA[x]; }), n = [w];
    if (kurz.length && kurz.length < w.length) n.push(kurz);
    (WEITERE_NAMEN[h.toLowerCase()] || []).forEach(function (x) { n.push(worte(x)); });
    return n;
  }
  /* „NetScaler ADC and NetScaler Gateway“, „Endpoint Manager Mobile (EPMM)“: jeder Name für sich, Kürzel in Klammern zählen mit */
  function produktNamen(p, hersteller) {
    var kuerzel = [], ohne = ohnePlattform(p).replace(/\(([^)]*)\)/g, function (_, k) { if (/^[A-Z0-9][A-Z0-9+-]{2,}$/.test(k)) kuerzel.push(k); return " "; });
    return ohne.split(/,|\/|\band\b|\bund\b/).concat(kuerzel).map(function (t) {
      var w = worte(t);
      hersteller.forEach(function (h) { if (w.length > h.length && folge(w, h) === 0) w = w.slice(h.length); });   // „Cisco IOS XE“ bei Cisco: Hersteller nicht doppelt
      return { alle: w, kern: w.filter(function (x) { return !ALLGEMEIN[x]; }) };
    }).filter(function (n) { return n.alle.length; });
  }
  function eigen(w) { return w.length >= 5 && !ALLGEMEIN[w] && !MEHRDEUTIG[w] && !/^\d/.test(w); }
  /* Passt ein Produktname? Gibt die Zahl der erkannten Wörter zurück, 0 = nein. */
  function passt(ganz, name, mitHersteller, ohneHersteller) {
    var zeile = ohneHersteller;
    if (zeile.length && name.kern.length && zeile.length < name.alle.length && name.kern[0] === zeile[0] && eigen(zeile[0]) && zeile.every(function (w) { return hat(name.alle, w); })) return 1;   // „MOVEit“ für „MOVEit Transfer“
    zeile = ganz;
    if (mitHersteller) {
      if (!name.kern.length) return folge(zeile, name.alle) >= 0 ? name.alle.length : 0;
      return name.kern.every(function (w) { return hat(zeile, w); }) ? name.kern.length : 0;
    }
    if (!name.kern.length || !name.kern.every(function (w) { return hat(zeile, w); })) return 0;
    if (name.kern.length === 1 && NUR_MIT_FIRMA[name.kern[0]]) return 0;
    var stelle = zeile.indexOf(name.kern[0]), anfang = stelle === 0 || (MEHRDEUTIG[name.kern[0]] && /^(\d|server$|xp$)/.test(zeile[stelle + 1] || ""));   // „PC-17 Windows 11“
    var eindeutig = name.kern.some(eigen);
    return anfang || eindeutig ? name.kern.length : 0;
  }

  function supportEnde(zeile, enden, stand) {
    var funde = [];
    enden.forEach(function (p) {
      var name = worte(p.name), kurz = name.length > 1 ? name.slice(1) : name, i = folge(zeile, name), k = name.length;
      if (i < 0 && !ALLGEMEIN[kurz[0]] && kurz[0] !== "linux" && folge(zeile, kurz) === 0 && !(p.id === "ios" && hat(zeile, "xe"))) { i = 0; k = kurz.length; }
      if (i < 0) return;
      var rest = zeile.slice(i + k);
      if (p.id === "windows" && rest[0] === "server") return;
      var beste = 0, treffer = [];
      p.z.forEach(function (z) {
        var t = zyklusWorte(p.id, z[0]);
        if (!t.w.every(function (w) { return rest.some(function (r) { return r === w || (!/^\d+$/.test(r) && r.indexOf(w + ".") === 0) || (w.indexOf(".") < 0 && r.split(".")[0] === w); }); })) return;
        if (t.w.length > beste) { beste = t.w.length; treffer = []; }
        if (t.w.length === beste) treffer.push({ name: p.name, version: t.w.join(" "), edition: t.ed, eol: z[1], erweitert: z[2] });
      });
      if (p.id === "windows") treffer = treffer.length ? nachEdition(zeile, treffer) : ausgelaufen(p, rest, stand);
      if (!treffer.length) treffer = [{ name: p.name, version: "", edition: "", eol: "" }];   // System bekannt, zu dieser Angabe steht kein Datum in den Daten
      funde = funde.concat(treffer);
    });
    return funde;
  }
  /* Windows: steht die Edition in der Zeile, nur diese; LTSC nur, wenn es dasteht */
  function nachEdition(zeile, treffer) {
    var ltsc = hat(zeile, "ltsc") || hat(zeile, "ltsb"), will = ltsc ? "LTSC" : hat(zeile, "pro") || hat(zeile, "home") ? "Pro" : hat(zeile, "enterprise") || hat(zeile, "education") ? "Enterprise" : "";
    var ohne = treffer.filter(function (t) { return /LTSC/.test(t.edition) === ltsc; });
    return ohne.filter(function (t) { return !t.edition || t.edition.indexOf(will) >= 0; });
  }
  /* „Windows 10“ ohne Version: nur eine Aussage, wenn alle normalen Versionen am Stand der Daten ausgelaufen sind */
  function ausgelaufen(p, rest, stand) {
    if (hat(rest, "ltsc") || hat(rest, "ltsb")) return [];
    var alle = p.z.map(function (z) { var t = zyklusWorte(p.id, z[0]); return { name: p.name, version: t.w.join(" "), edition: t.ed, eol: z[1], erweitert: z[2], haupt: t.w[0] }; })
      .filter(function (t) { return t.haupt === rest[0] && !/LTSC/.test(t.edition); }).sort(function (a, b) { return a.eol < b.eol ? 1 : -1; });
    return alle.length && alle[0].eol < stand ? alle.slice(0, 1) : [];
  }
  /* endoflife-Zyklus „11-25h2-e“: Version und Edition getrennt */
  function zyklusWorte(id, z) {
    var t = String(z).toLowerCase().split("-"), ed = "";
    if (id === "windows") { ed = { w: "Home/Pro", e: "Enterprise/Education" }[t[2]] || ""; if (t.indexOf("lts") > 1) ed = t.indexOf("iot") > 1 ? "IoT LTSC" : "LTSC"; t = t.slice(0, 2); }
    return { w: t, ed: ed };
  }

  /* Alle Produkte des KEV, die zu den Wörtern einer Zeile (oder Zelle) passen */
  function suche(z, basis) {
    var moeglich = einmalig([].concat.apply([], z.map(function (w) { return basis.schatz[w] || []; })));   // nur Hersteller, von denen ein Wort vorkommt
    var genannt = moeglich.filter(function (h) { return h.namen.some(function (n) { return folge(z, n) >= 0; }); }), treffer = [];
    (genannt.length ? genannt : moeglich).forEach(function (h) {
      var ohne = genannt.length ? z.filter(function (w) { return !h.namen.some(function (n) { return hat(n, w); }); }) : z;
      h.produkte.forEach(function (p) {
        var w = p.sammel ? 0 : Math.max.apply(null, p.namen.map(function (n) { return passt(z, n, genannt.length > 0, ohne); }).concat(0));
        if (w) treffer.push({ w: w, h: h, d: p.d });
      });
    });
    if (!genannt.length && treffer.length) {   // ohne Hersteller nur die genaueste Übereinstimmung: „IOS XE 17“ ist Cisco, nicht Apple
      var max = Math.max.apply(null, treffer.map(function (t) { return t.w; })), beste = {};
      treffer.forEach(function (t) { if (t.w === max) beste[t.h.name] = 1; });
      treffer = treffer.filter(function (t) { return beste[t.h.name]; });
    }
    return { genannt: genannt, treffer: treffer };
  }
  function einmalig(liste) { return liste.filter(function (x, i) { return liste.indexOf(x) === i; }); }
  /* Eine Zeile der Liste: { zeile, art: kev | hersteller | leer, treffer: [Produkte], firmen, sammel, enden, gelesen }.
     Tabellenzeilen werden als Ganzes und Zelle für Zelle verglichen, damit „PC-17; Windows 11; Müller“ nicht am Rechnernamen scheitert. */
  function pruefeZeile(text, basis) {
    var zellen = String(text).split(/[,;|\t]/), folgen = einmalig(zellen.length > 1 ? [text].concat(zellen) : [text]).map(function (t) { return normiere(t, basis.schatz); }).filter(function (z) { return z.length; });
    var funde = folgen.map(function (z) { return suche(z, basis); }), gelesen = "";
    if (!funde.some(function (f) { return f.treffer.length; })) folgen.forEach(function (z) {
      var neu = berichtige(z, basis), f = neu && suche(neu, basis);
      if (f && (f.treffer.length || f.genannt.length)) { funde.push(f); folgen.push(neu); gelesen = gelesen || neu.join(" "); }
    });
    var treffer = einmalig([].concat.apply([], funde.map(function (f) { return f.treffer.map(function (t) { return t.d; }); })));
    var genannt = einmalig([].concat.apply([], funde.map(function (f) { return f.genannt; })));
    var firmen = treffer.length ? basis.liste.filter(function (h) { return h.produkte.some(function (p) { return treffer.indexOf(p.d) >= 0; }); }) : genannt, sammel = [];
    firmen.forEach(function (h) { h.produkte.forEach(function (p) { if (p.sammel) sammel.push(p.d); }); });
    var enden = {};
    folgen.forEach(function (z) { supportEnde(z, basis.enden, basis.stand).forEach(function (e) { enden[e.name + e.version + e.edition] = e; }); });
    enden = Object.keys(enden).map(function (k) { return enden[k]; });
    enden = enden.filter(function (e) { return e.eol || !enden.some(function (x) { return x.eol && x.name === e.name; }); });
    return { zeile: text, art: treffer.length ? "kev" : genannt.length ? "hersteller" : "leer", treffer: treffer, firmen: firmen.map(function (h) { return { name: h.name, produkte: haeufigste(h) }; }),
      sammel: sammel, enden: enden, gelesen: gelesen };
  }
  function haeufigste(h) { return h.produkte.filter(function (p) { return !p.sammel; }).map(function (p) { return p.d; }).sort(function (a, b) { return b.n - a.n; }).map(function (d) { return d.p; }); }
  function zeilen(text) {
    var gesehen = {};
    return String(text).split(/\r?\n/).map(function (t) { return t.replace(/^[\s*•\-–]+|[\s;,|]+$/g, "").replace(/\s*[;\t]\s*/g, "; ").slice(0, 200); })
      .filter(function (t) { var k = t.toLowerCase(); if (!/[a-z]/i.test(t) || gesehen[k]) return false; gesehen[k] = 1; return true; });
  }
  function summe(liste, feld) { return liste.reduce(function (n, p) { return n + p[feld]; }, 0); }
  function neueste(liste) {
    var alle = []; liste.forEach(function (p) { alle = alle.concat(p.cves); });
    return alle.sort(function (a, b) { return a[1] < b[1] ? 1 : a[1] > b[1] ? -1 : a[0] < b[0] ? 1 : -1; }).slice(0, 3);
  }
  function besterRang(liste) { return liste.map(function (p) { return p.rang; }).filter(Boolean).sort(function (a, b) { return a[0] - b[0]; })[0] || null; }
  /* Reihenfolge der Ergebnisse: Rangliste, neu in 30 Tagen, neuester Eintrag, dann nur Hersteller, dann ohne Eintrag */
  function ordne(e) {
    var art = { kev: 0, hersteller: 1, leer: 2 };
    return e.map(function (x, i) { var r = besterRang(x.treffer), n = neueste(x.treffer)[0]; return { x: x, i: i, s: [art[x.art], r ? r[0] : 999, -summe(x.treffer, "neu"), n ? -Date.parse(n[1]) : 0] }; })
      .sort(function (a, b) { for (var k = 0; k < 4; k++) if (a.s[k] !== b.s[k]) return a.s[k] - b.s[k]; return a.i - b.i; }).map(function (o) { return o.x; });
  }

  var api = { worte: worte, vorbereiten: vorbereiten, pruefeZeile: pruefeZeile, zeilen: zeilen, ordne: ordne, neueste: neueste, besterRang: besterRang };
  if (typeof module === "object" && module.exports) { module.exports = api; return; }

  var doc = root.document, en = doc.documentElement.lang === "en", form = doc.getElementById("ag-form"), feld = doc.getElementById("ag-text"), aus = doc.getElementById("ag-aus");
  if (!form) return;
  var basis = null, laedt = null;
  function pick(de, e) { return en ? e : de; }
  function el(tag, cls, text) { var e = doc.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }
  function datum(iso) { return new Date(iso + "T00:00:00Z").toLocaleDateString(en ? "en-GB" : "de-DE", { timeZone: "UTC", day: "2-digit", month: en ? "short" : "2-digit", year: "numeric" }); }
  function zahl(n) { return n.toLocaleString(en ? "en-GB" : "de-DE"); }
  function cveLink(c) { var a = el("a", "", c); a.href = "https://nvd.nist.gov/vuln/detail/" + c; a.target = "_blank"; a.rel = "noopener"; return a; }
  function laden() {
    if (basis) return Promise.resolve(basis);
    if (!laedt) laedt = fetch("/data/abgleich.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) { basis = vorbereiten(d); return basis; }).catch(function (e) { laedt = null; throw e; });
    return laedt;
  }

  function marke(e, rang, neu) {
    if (e.art === "hersteller") return pick("nur Hersteller", "vendor only");
    if (e.art === "leer") return pick("nicht gefunden", "not found");
    return rang ? pick("zuerst prüfen", "check first") : neu ? pick("neu angegriffen", "newly attacked") : pick("im KEV", "in the KEV");
  }
  /* Der Teil der Karte für Produkte, die im KEV stehen: Platz, Zahlen, neueste Lücken, Fundstelle */
  function kevTeil(k, e, rang, neu) {
    var n = summe(e.treffer, "n"), rw = summe(e.treffer, "rw");
    if (rang) {
      var r = el("p", "ag-rang", pick("Platz " + rang[0] + " der Rangliste „Zuerst patchen“: ", "Rank " + rang[0] + " in “Patch first”: ")); r.appendChild(cveLink(rang[1])); k.appendChild(r);
    }
    k.appendChild(el("p", "", pick(zahl(n) + (n === 1 ? " angegriffene Lücke" : " angegriffene Lücken") + " im Katalog, " + (neu ? neu + " neu in 30 Tagen" : "keine neu in 30 Tagen") + ".", zahl(n) + (n === 1 ? " attacked flaw" : " attacked flaws") + " in the catalogue, " + (neu || "none") + " new in 30 days.")
      + (rw ? pick(" Bekannt aus Ransomware-Angriffen: ", " Known from ransomware attacks: ") + rw + "." : "")));
    var ul = el("ul", "ag-c mono");
    neueste(e.treffer).forEach(function (c) { var li = el("li", ""); li.appendChild(cveLink(c[0])); li.appendChild(el("span", "dim", pick(" im KEV seit ", " in KEV since ") + datum(c[1]))); ul.appendChild(li); });
    k.appendChild(ul);
    var namen = e.treffer.map(function (p) { return p.h + " " + p.p; }), mehr = namen.length - 4;
    k.appendChild(el("p", "dim fine", pick("Gefunden als: ", "Found as: ") + namen.slice(0, 4).join(" · ") + (mehr > 0 ? pick(" und " + mehr + " weitere", " and " + mehr + " more") : "")));
  }
  function sammelText(n) {
    return pick("Dazu " + (n === 1 ? "1 Eintrag, bei dem" : n + " Einträge, bei denen") + " der Katalog kein einzelnes Produkt nennt.", "Plus " + (n === 1 ? "1 entry" : n + " entries") + " where the catalogue names no single product.");
  }
  function endeText(s, vorbei) {
    return s.name + " " + s.version.toUpperCase() + (s.edition ? " " + s.edition : "") + ": " + (vorbei ? pick("Support endete am ", "support ended on ") : pick("Support bis ", "supported until ")) + datum(s.eol)
      + (typeof s.erweitert === "string" && s.erweitert > s.eol ? pick(", erweitert (meist kostenpflichtig) bis ", ", extended (usually paid) until ") + datum(s.erweitert) : "") + ".";
  }
  function karte(e) {
    var k = el("article", "ag-k ag-" + e.art), kopf = el("div", "ag-kopf"), neu = summe(e.treffer, "neu"), rang = besterRang(e.treffer);
    kopf.appendChild(el("h2", "", e.zeile.replace(/\s*;\s*/g, " · "))); kopf.appendChild(el("span", "ag-m mono" + (rang || neu ? " ag-heiss" : ""), marke(e, rang, neu))); k.appendChild(kopf);
    if (e.gelesen) k.appendChild(el("p", "ag-gelesen", pick("Vermutlich ein Tippfehler, gelesen als: ", "Probably a typo, read as: ") + e.gelesen));
    if (e.art === "kev") kevTeil(k, e, rang, neu);
    else if (e.art === "hersteller") e.firmen.forEach(function (f) {
      var mehr = f.produkte.length - 6;
      k.appendChild(el("p", "", pick("Unter diesem Namen steht das Produkt nicht im Katalog. Von " + f.name + " stehen dort: ", "The product is not in the catalogue under this name. Listed from " + f.name + ": ") + (f.produkte.slice(0, 6).join(" · ") || "–") + (mehr > 0 ? pick(" und " + mehr + " weitere", " and " + mehr + " more") : "") + "."));
    });
    else k.appendChild(el("p", "", pick("Keine Entwarnung: Unter diesem Namen steht nichts im Katalog. Er nennt nur Lücken mit belegten Angriffen und schreibt manche Produkte anders. Meldungen des Herstellers prüfen.", "Not an all-clear: nothing is listed under this name. The catalogue only holds flaws with confirmed attacks and spells some products differently. Check the vendor's advisories.")));
    if (e.sammel.length) k.appendChild(el("p", "dim fine", sammelText(summe(e.sammel, "n"))));
    e.enden.forEach(function (s) {
      if (!s.eol) { k.appendChild(el("p", "ag-ende dim fine", pick("Support-Ende " + s.name + ": zu dieser Angabe nicht in den Daten. Version ergänzen oder beim Hersteller prüfen.", "End of support for " + s.name + ": not in the data for this entry. Add the version or check with the vendor."))); return; }
      var tage = Math.round((Date.parse(s.eol) - Date.now()) / TAG_MS);
      k.appendChild(el("p", "ag-ende" + (tage < 0 ? " ag-vorbei" : tage < 183 ? " ag-bald" : ""), endeText(s, tage < 0)));
    });
    return k;
  }
  function csv(liste) {
    var trenner = en ? "," : ";", zelle = function (t) { t = String(t); return '"' + (/^[=+\-@\t\r]/.test(t) ? "'" : "") + t.replace(/"/g, '""') + '"'; };
    var kopf = pick("Produkt|Ergebnis|Lücken im KEV|neu in 30 Tagen|mit Ransomware|Rang|neueste CVE|im KEV seit|Support-Ende", "Product|Result|flaws in KEV|new in 30 days|with ransomware|Rank|latest CVE|in KEV since|End of support").split("|");
    return "\ufeff" + [kopf].concat(liste.map(function (e) {
      var c = neueste(e.treffer)[0] || ["", ""], r = besterRang(e.treffer);
      return [e.zeile, { kev: "KEV", hersteller: pick("nur Hersteller", "vendor only"), leer: pick("nicht gefunden (keine Entwarnung)", "not found (not an all-clear)") }[e.art], summe(e.treffer, "n"), summe(e.treffer, "neu"), summe(e.treffer, "rw"), r ? r[0] : "", c[0], c[1], e.enden.map(function (s) { return s.eol; }).filter(Boolean).join(" ")];
    })).map(function (z) { return z.map(zelle).join(trenner); }).join("\r\n") + "\r\n";
  }
  function zeige(liste, zuviel) {
    var n = function (a) { return liste.filter(function (e) { return e.art === a; }).length; };
    aus.textContent = "";
    if (!liste.length) { aus.appendChild(el("p", "ag-leerfeld dim", pick("Noch keine Produkte eingetragen.", "No products entered yet."))); return; }
    var s = el("div", "ag-sum");
    [[n("kev"), pick("im KEV", "in the KEV"), "kev"], [n("hersteller"), pick("nur Hersteller", "vendor only"), "hersteller"], [n("leer"), pick("nicht gefunden", "not found"), "leer"]].forEach(function (x) { var d = el("p", "ag-z ag-z-" + x[2]); d.appendChild(el("b", "", String(x[0]))); d.appendChild(el("span", "", x[1])); s.appendChild(d); });
    aus.appendChild(s);
    var zeile = el("p", "ag-stand fine dim", pick("Stand " + datum(basis.stand) + ", verglichen mit " + zahl(basis.gesamt) + " Einträgen. ", "As of " + datum(basis.stand) + ", compared with " + zahl(basis.gesamt) + " entries. ")), b = el("button", "mono ag-csv", pick("Als CSV sichern", "Save as CSV"));
    b.type = "button";
    b.addEventListener("click", function () {
      var u = URL.createObjectURL(new Blob([csv(liste)], { type: "text/csv;charset=utf-8" })), a = el("a"); a.href = u; a.download = pick("abgleich-", "check-") + basis.stand + ".csv"; doc.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 3000);
    });
    zeile.appendChild(b); aus.appendChild(zeile);
    aus.appendChild(el("p", "ag-warn", pick("Verglichen werden Namen, keine Versionen: Ein Treffer kann bei dir längst gepatcht sein, und „nicht gefunden“ ist keine Entwarnung.", "Names are compared, not versions: a match may already be patched on your side, and “not found” is not an all-clear.")));
    if (zuviel > 0) aus.appendChild(el("p", "ag-warn", pick("Verglichen wurden die ersten " + zahl(MAX_ZEILEN) + " verschiedenen Zeilen, " + zahl(zuviel) + " weitere nicht.", "The first " + zahl(MAX_ZEILEN) + " different lines were compared, " + zahl(zuviel) + " more were not.")));
    liste.slice(0, MAX_KARTEN).forEach(function (e) { aus.appendChild(karte(e)); });
    if (liste.length > MAX_KARTEN) {
      var rest = el("button", "mono ag-csv", pick("Weitere " + zahl(liste.length - MAX_KARTEN) + " anzeigen", "Show " + zahl(liste.length - MAX_KARTEN) + " more")); rest.type = "button";
      rest.addEventListener("click", function () { rest.remove(); liste.slice(MAX_KARTEN).forEach(function (e) { aus.appendChild(karte(e)); }); });
      aus.appendChild(rest);
    }
  }
  function starte() {
    var z = zeilen(feld.value);
    return laden().then(function () { zeige(ordne(z.slice(0, MAX_ZEILEN).map(function (t) { return pruefeZeile(t, basis); })), z.length - MAX_ZEILEN); })
      .catch(function () { aus.textContent = ""; aus.appendChild(el("p", "ag-leerfeld", pick("Die Vergleichsdaten ließen sich nicht laden. Bitte später noch einmal versuchen.", "The reference data could not be loaded. Please try again later."))); });
  }
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    starte().then(function () { if (root.matchMedia("(max-width:899px)").matches) aus.scrollIntoView({ block: "start" }); });
  });
  doc.getElementById("ag-bsp").addEventListener("click", function () {
    feld.value = ["Windows Server 2019", "Windows 11 25H2", "Microsoft Exchange Server", "FortiOS 7.4", "Cisco IOS XE 17.12", "VMware ESXi 8.0", "Citrix NetScaler", "Google Chrome", "Ubuntu 22.04", "SAP NetWeaver", "Cisco Webex", "Nextcloud"].join("\n");
    starte();
  });
  doc.getElementById("ag-leer").addEventListener("click", function () { feld.value = ""; aus.textContent = ""; feld.focus(); });
})(typeof window !== "undefined" ? window : {});
