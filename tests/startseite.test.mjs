// Startseite im Browser-Ersatz: echtes Gerüst, echte Tagesdaten. Geprüft wird, was unabhängig vom Tag gelten muss.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { seite, pause, lies, lokalesFetch, sende } from './helfer/seite.mjs';

const SKRIPTE = [...lies('index.html').matchAll(/<script src="\/([\w-]+\.js)"/g)].map((m) => m[1]);
const LAGE = JSON.parse(lies('data/lage.json'));
const PRIO = LAGE.patches.prioritaet.liste;

/** Startseite laden, bis alles gezeichnet ist, den Fall ausführen und danach aufräumen. */
async function start(o, fall) {
  const s = seite(o.lang === 'en' ? 'en/index.html' : 'index.html', o), konsole = console.error;
  if (!o.offline) console.error = (e) => { s.fehler.push(e); };   // die Seite fängt Fehler ab und schreibt sie in die Konsole: im Test zählen sie
  else console.error = () => {};
  try {
    // modus.js, team.js zuerst wie im Kopf der Seite, die Skripte mit defer zuletzt
    const spaet = ['matrix.js', 'skins.js', 'frisch.js', 'hilfe.js'];
    s.lade(...SKRIPTE.filter((d) => !spaet.includes(d)), ...spaet);
    sende(s.doc, 'DOMContentLoaded');
    for (let i = 0; i < 200 && !s.fehler.length && !s.$('#lb-liste').children.length; i++) await pause(10);
    await pause(30);
    await fall(s);
    assert.deepEqual(s.fehler.map((e) => e.stack), []);
  } finally { console.error = konsole; s.ende(); }
}
const mit = (alle, text) => alle.find((e) => e.textContent.includes(text));

for (const lang of ['de', 'en']) {
  test(`Startseite zeichnet alle Teile (${lang})`, () => start({ lang }, async (s) => {
    assert.ok(!s.doc.documentElement.classList.contains('lade'), 'Seite bleibt versteckt');
    assert.match(s.$('#fazit').textContent, lang === 'de' ? /Lage/ : /Situation/);
    assert.equal(s.$$('#p-zuerst li[data-i]').length, PRIO.length);
    assert.ok(s.$$('#neu tr, #p-kev tr').length > 3);
    assert.ok(s.$('#rs-chart').children.length > 5);
    assert.ok(s.$('#verlauf').children.length > 5);
    // keine unübersetzten oder kaputten Werte
    assert.doesNotMatch(s.$('main').textContent, /undefined|NaN|\[object/);
  }));
}

test('Bereiche filtern die Rangliste, Haken und Stichwort bleiben im Browser', () => start({}, async (s) => {
  const knoepfe = () => s.$$('.b-btns button'), sichtbar = () => s.$$('#p-zuerst li[data-i]').filter((l) => !l.hidden);
  assert.ok(knoepfe().length > 5);
  for (const b of knoepfe()) if (b.dataset.b !== 'alle') b.click();   // alle einzeln an: jede Kachelart kommt einmal vor
  assert.ok(s.$$('.b-k').length > 5);
  assert.doesNotMatch(s.$('.b-kacheln').textContent, /undefined|NaN/);
  const namen = s.$$('.b-kn').map((k) => k.textContent);
  assert.equal(new Set(namen).size, namen.length, 'ein Hersteller steht doppelt: ' + namen);
  knoepfe()[0].click();
  assert.equal(sichtbar().length, PRIO.length);
  const ber = PRIO[0].bereich, b = knoepfe().find((k) => k.dataset.b === ber);
  b.click();
  assert.equal(b.getAttribute('aria-pressed'), 'true');
  assert.equal(sichtbar().length, PRIO.filter((p) => p.bereich === ber).length);
  assert.equal(s.speicher.get('cl_bereich'), ber);
  mit(s.$$('#p-werk button'), 'Alle zeigen').click();
  assert.equal(sichtbar().length, PRIO.length);
  const f = s.$('#p-filter'); f.value = 'gibt es ganz sicher nicht'; sende(f, 'input');
  assert.equal(sichtbar().length, 0);
  f.value = ''; sende(f, 'input');
  const cb = s.$('#p-zuerst input'); cb.checked = true; cb.type = 'checkbox'; sende(cb, 'change');
  assert.ok(Object.keys(JSON.parse(s.speicher.get('cl_erledigt'))).length === 1);
  cb.checked = false; sende(cb, 'change');
  assert.equal(s.speicher.get('cl_erledigt'), '{}');
}));

test('Kopieren und Exportieren nehmen die sichtbare Liste', () => start({}, async (s) => {
  let gedruckt = 0; s.w.print = () => { gedruckt++; };
  for (const b of s.$$('#p-werk .p-btns button')) b.click();
  assert.ok(s.kopiert.some((t) => t.includes(PRIO[0].cves[0] || PRIO[0].titel)));
  const dateien = await Promise.all(s.geladen.filter((g) => g && g.text).map((g) => g.text()));
  assert.ok(dateien.length > 0); assert.equal(gedruckt, 1);
  // keine Zelle darf in einer Tabellenkalkulation als Formel starten
  for (const d of dateien) assert.doesNotMatch(d, /(^|[;,])"?[=@]/m);
}));

test('Frist der CISA steht in der Rangliste, wenn die Lücke im KEV ist', () => {
  const lage = structuredClone(LAGE);
  Object.assign(lage.patches.prioritaet.liste[0], { frist: '2020-01-02' });
  Object.assign(lage.patches.prioritaet.liste[1], { frist: new Date(Date.now() + 3 * 864e5).toISOString().slice(0, 10) });
  return start({ fetch: lokalesFetch({ 'data/lage.json': lage }) }, async (s) => {
    const li = s.$$('#p-zuerst li[data-i]');
    assert.match(li[0].textContent, /CISA-Frist: .*2020 \(abgelaufen\)/);
    assert.ok(li[0].querySelector('.fr-over'));
    assert.ok(li[1].querySelector('.fr-bald'));
  });
});

test('Satz zur Menge der Lücken kommt aus den Daten, ohne Vielfaches bleibt der feste Satz', async () => {
  const lage = structuredClone(LAGE), monat = (n, d) => ({ ...Object.values(LAGE.patches.microsoft.monate)[0], cves: n, erste_veroeffentlichung: d, vorab: false });
  lage.patches.microsoft.monate = { '2030-May': monat(4321, '2030-05-14T08:00:00'), '2029-May': monat(100, '2029-05-08T08:00:00') };
  await start({ fetch: lokalesFetch({ 'data/lage.json': lage }) }, async (s) => assert.match(s.$('[data-t="l_menge"]').textContent, /Mai 2029 100, im Mai 2030 4\.321/));
  lage.patches.microsoft.monate['2029-May'].cves = 4000;
  await start({ fetch: lokalesFetch({ 'data/lage.json': lage }) }, async (s) => assert.doesNotMatch(s.$('[data-t="l_menge"]').textContent, /2030/));
});

test('Ohne Daten bleibt die Seite benutzbar und sagt es', () => start({ offline: true, fetch: async () => { throw new Error('offline'); } }, async (s) => {
  assert.ok(!s.doc.documentElement.classList.contains('lade'));
  assert.doesNotMatch(s.$('main').textContent, /undefined|NaN/);
}));

test('Menüs, Reiter und Tastatur', () => start({}, async (s) => {
  for (const b of s.$$('.tabs button')) { b.click(); assert.equal(b.getAttribute('aria-selected'), 'true'); sende(b, 'keydown', { key: 'ArrowRight' }); sende(b, 'keydown', { key: 'ArrowLeft' }); sende(b, 'keydown', { key: 'x' }); }
  const nm = s.$('.nm .nm-k'); nm.click();
  assert.equal(nm.getAttribute('aria-expanded'), 'true');
  sende(s.doc.body, 'keydown', { key: 'Escape' });
  assert.equal(nm.getAttribute('aria-expanded'), 'false');
  const mb = s.$('#menue-knopf'); mb.click();
  assert.equal(mb.getAttribute('aria-expanded'), 'true'); assert.match(mb.textContent, /Schließen/);
  sende(s.doc.body, 'keydown', { key: 'Escape' });
  assert.equal(mb.getAttribute('aria-expanded'), 'false');
  const m = s.$$('details.dd'); m.forEach((d) => { d.open = true; sende(d, 'toggle', { bubbles: false }); });
  assert.equal(m.filter((d) => d.open).length, 1);
  sende(s.doc.body, 'click'); assert.equal(m.filter((d) => d.open).length, 0);
  for (const a of s.$$('.dd-box a, a[data-offen], .nm-box a')) a.click();
  s.$('.guide-blatt a').click();
  const dlg = s.$('.blatt-dlg'); assert.ok(dlg.open); s.$('.blatt-zu').click(); assert.ok(!dlg.open);
}));

test('Pegel: 1 Jahr und zurück, die Bausteinliste bleibt dabei zu', () => start({}, async (s) => {
  const t = s.$$('.kz-tabs button'); assert.equal(t.length, 2);
  const zu = s.$('#rd-signale').hidden;
  t[1].click(); assert.equal(t[1].getAttribute('aria-pressed') ?? t[1].getAttribute('aria-selected'), 'true');
  t[0].click();
  assert.equal(s.$('#rd-signale').hidden, zu);
  assert.equal(s.$$('#rd-signale').length, 1);
  assert.ok(s.$('#rd-signale').children.length > 0);
}));

for (const lang of ['de', 'en']) {
  test(`Berichte laden erst beim Öffnen, Auswahl und Link gehen (${lang})`, () => start({ lang }, async (s) => {
    const sek = s.$('#k-berichte'), box = s.$('#br-box'), daten = JSON.parse(lies('data/berichte.json')).berichte;
    assert.equal(box.querySelectorAll('article').length, 0);
    sek.open = true; sende(sek, 'toggle', { bubbles: false }); await pause(30);
    assert.equal(box.querySelectorAll('article').length, 1);
    for (const b of s.$$('#br-art button')) {
      b.click();
      const passend = daten.filter((x) => x.art === b.dataset.art);
      assert.equal(s.$$('#br-wahl option').length, passend.length);
      if (passend.length > 1) { s.$('#br-wahl').value = passend[1].id; sende(s.$('#br-wahl'), 'change'); assert.ok(box.textContent.includes(lang === 'de' ? passend[1].satz : passend[1].satz_en)); }
      for (const k of box.querySelectorAll('.br-kn button')) k.click();
    }
    assert.doesNotMatch(box.textContent, /undefined|NaN/);
    await pause(30);
    assert.ok(s.kopiert.some((t) => t.includes(lang === 'de' ? '/bericht/' : '/en/bericht/')));
  }));
}

test('Bericht per Adresse öffnet sofort, fehlende Datei wird gemeldet', async () => {
  const id = JSON.parse(lies('data/berichte.json')).berichte[1].id;
  await start({ suche: '?bericht=' + id }, async (s) => { await pause(30); assert.ok(s.$('#k-berichte').open); assert.ok(s.$('#br-box article')); });
  await start({ suche: '?bericht=' + id, fetch: lokalesFetch({ 'data/berichte.json': null }) }, async (s) => { await pause(30); assert.match(s.$('#br-box').textContent, /ließen sich nicht laden/); });
});

test('Tabellen sortieren und filtern', () => start({}, async (s) => {
  globalThis.CL.tabellenAusbauen();
  let sortiert = 0;
  for (const t of s.$$('main table')) {
    const th = t.querySelectorAll('th.th-s'), tb = t.tBodies[0]; if (!th.length || !tb) continue;
    const vorher = tb.rows.length;
    for (const h of th) { h.click(); assert.equal(h.getAttribute('aria-sort'), 'ascending'); sende(h, 'keydown', { key: 'Enter' }); assert.equal(h.getAttribute('aria-sort'), 'descending'); }
    assert.equal(tb.rows.length, vorher); sortiert++;
  }
  assert.ok(sortiert > 3);
  for (const f of s.$$('.tw-f, .tw-cf')) { f.value = 'zzzz-kein-treffer'; sende(f, 'input'); f.value = ''; sende(f, 'input'); }
  const f = s.$('.tw-f'), t = [f.nextElementSibling, ...(f.nextElementSibling.querySelectorAll('table'))].find((x) => x.localName === 'table');
  f.value = 'zzzz-kein-treffer'; sende(f, 'input'); assert.ok(t.tBodies[0].rows.every((r) => r.hidden));
}));

test('Kalender: Termine als Datei', () => start({}, async (s) => {
  const vor = s.geladen.length;
  for (const b of s.$$('button')) if (/ics|Kalender/i.test(b.textContent + b.id)) b.click();
  const t = (await Promise.all(s.geladen.slice(vor).filter((g) => g && g.text).map((g) => g.text()))).find((x) => x.startsWith('BEGIN:VCALENDAR'));
  assert.ok(t, 'keine .ics-Datei');
  assert.match(t, /END:VCALENDAR\s*$/);
  assert.equal(t.match(/BEGIN:VEVENT/g).length, t.match(/END:VEVENT/g).length);
}));

test('Skins, Red Team und Matrix', () => start({ suche: '?team=red&matrix=2', tempo: 0.002 }, async (s) => {
  const R = s.doc.documentElement;
  assert.ok(R.classList.contains('team-rot')); assert.ok(R.classList.contains('matrix2'));
  for (const b of s.$$('.dd-skin button[data-skin]')) { b.click(); assert.equal(b.getAttribute('aria-pressed'), 'true', b.dataset.skin); }
  await pause(120);
  s.$('.pl[data-team="blau"]').click(); assert.ok(!R.classList.contains('team-rot'));
}));

test('Zahlen: Trenner enger gesetzt, der Text bleibt derselbe', () => start({}, async (s) => {
  const p = s.doc.createElement('p'); p.className = 'mono'; p.textContent = 'Wert 74,5 am 23.12.2026'; s.$('main').appendChild(p);
  s.beobachter.filter((b) => b.ziel === s.doc.body).forEach((b) => b.f([{ type: 'childList', addedNodes: [p] }]));
  assert.ok(p.querySelector('z-d')); assert.equal(p.textContent, 'Wert 74,5 am 23.12.2026');
}));

test('Fachwörter sind antippbar', () => start({}, async (s) => {
  const b = s.$('.bg'); assert.ok(b); b.click();
  assert.equal(s.$('#bg-pop .bg-t').textContent, b.getAttribute('data-bg')); assert.ok(s.$('#bg-pop .bg-d').textContent.length > 10);
  s.$('#bg-pop a').click();
}));

test('Home-Bildschirm: Ziehen lädt neu, waagerechtes Wischen nicht', () => start({ app: true }, async (s) => {
  const ziel = s.$('#fazit'), zug = (dx, dy) => { sende(ziel, 'touchstart', { touches: [{ clientX: 0, clientY: 0 }] }); sende(ziel, 'touchmove', { touches: [{ clientX: dx, clientY: dy }] }); sende(ziel, 'touchend'); };
  zug(200, 10); await pause(20); assert.ok(!s.ort.neu);
  zug(0, 40); await pause(20); assert.ok(!s.ort.neu);
  zug(0, 300); await pause(20); assert.ok(s.ort.neu);
  s.doc.hidden = true; sende(s.doc, 'visibilitychange'); s.doc.hidden = false; sende(s.doc, 'visibilitychange'); sende(ziel, 'touchcancel');
}));

test('Drucken klappt alles auf und danach wieder zu', () => start({}, async (s) => {
  const offen = () => s.$$('main details').filter((d) => d.open).length, vor = offen();
  s.w.dispatchEvent({ type: 'beforeprint' }); assert.ok(offen() > vor);
  s.w.dispatchEvent({ type: 'afterprint' }); assert.equal(offen(), vor);
}));
