// Echte Seite im Browser-Ersatz: liest den Body einer Seite aus site/ (ohne Skripte), baut ihn in mini-dom auf
// und lädt dann die Skripte der Seite. So laufen die Browser-Skripte gegen ihr echtes Gerüst und ihre Abdeckung zählt.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';
import { dirname, join } from 'node:path';
import { umgebung, html, Ereignis } from './mini-dom.mjs';

const ECHT = globalThis.setTimeout;
/** Echte Wartezeit (die Zeitgeber der Seite sind abgekoppelt und halten den Prozess nicht). */
export const pause = (ms = 0) => new Promise((r) => ECHT(r, ms));
export { Ereignis };
export const WURZEL = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
export const lies = (pfad) => readFileSync(join(WURZEL, 'site', pfad), 'utf8');

function koerper(pfad) {
  const t = lies(pfad).replace(/<!--[\s\S]*?-->/g, '').replace(/<(script|style|noscript)[\s\S]*?<\/\1>/gi, '');
  const m = /<body[^>]*>([\s\S]*)<\/body>/i.exec(t);
  return m ? m[1] : t;
}

const zeilen = (e) => e.children.filter((k) => k.localName === 'tr');
const TEXTE = 4;

/* Was mini-dom für diese Seite noch fehlt: Tabellen, Textläufer, Popover, Dialog, Maße. */
function ergaenze(doc) {
  const El = Object.getPrototypeOf(doc.createElement('div'));
  if (El.ergaenzt) return El;
  const lese = (n, f, s) => Object.defineProperty(El, n, { get: f, set: s, configurable: true });
  El.ergaenzt = true;
  lese('nodeName', function () { return this.tagName; });
  lese('tHead', function () { return this.children.find((k) => k.localName === 'thead') || null; });
  lese('tBodies', function () { return this.children.filter((k) => k.localName === 'tbody'); });
  lese('rows', function () { return zeilen(this); });
  lese('cells', function () { return this.children.filter((k) => /^t[dh]$/.test(k.localName)); });
  lese('colSpan', function () { return +(this.getAttribute('colspan') || 1); }, function (v) { this.setAttribute('colspan', v); });
  lese('ownerSVGElement', function () { return this.localName !== 'svg' && this.closest('svg') || null; });
  lese('innerHTML', function () { return this._html || ''; }, function (h) { this.replaceChildren(); this._html = String(h); html(this.ownerDocument, String(h), this); });
  for (const n of ['clientWidth', 'clientHeight', 'offsetWidth', 'offsetHeight']) lese(n, () => 400);
  lese('popover', function () { return this.getAttribute('popover'); });
  El.getBoundingClientRect = () => ({ top: 10, left: 10, width: 700, height: 200, bottom: 210, right: 710 });
  El.showPopover = function () { this.offen = true; };
  El.hidePopover = function () { this.offen = false; };
  El.showModal = function () { this.open = true; };
  El.close = function () { this.open = false; this.dispatchEvent(new Ereignis('close', { bubbles: false })); };
  El.select = function () {};
  const Kn = Object.getPrototypeOf(El);
  Kn.replaceChild = function (neu, alt) { this.insertBefore(neu, alt); alt.remove(); return alt; };
  Kn.cloneNode = function (tief) {
    const k = this.nodeType === 3 ? this.ownerDocument.createTextNode(this.data) : this.ownerDocument.createElementNS(this.namespaceURI, this.localName);
    if (this.attribute) for (const [n, v] of this.attribute) k.setAttribute(n, v);
    if (tief) for (const x of this.kinder) k.appendChild(x.cloneNode(true));
    return k;
  };
  return El;
}

function* texte(k) { for (const x of k.kinder) { if (x.nodeType === 3) yield x; else yield* texte(x); } }

/** Baut die Umgebung für eine Seite auf. Optionen: lang, fetch, suche (?…), hash, gespeichert (localStorage), app (Home-Bildschirm), ruhig (weniger Bewegung), schmal (bis 899 px). */
export function seite(pfad, { lang = 'de', fetch = lokalesFetch(), hash = '', suche = '', tempo = 0.01, gespeichert = {}, app = false, ruhig = false, schmal = true } = {}) {
  const u = umgebung({ url: 'https://localhost/' + pfad.replace(/index\.html$/, '') + suche + hash, lang, fetch });
  const g = globalThis, vorher = new Map(), beobachter = [], zeit = [], fehler = [], kopiert = [], geladen = [];
  const setze = (k, v) => { vorher.set(k, Object.getOwnPropertyDescriptor(g, k)); Object.defineProperty(g, k, { value: v, configurable: true, writable: true }); };
  const El = ergaenze(u.doc);
  setze('matchMedia', (q) => ({ matches: /reduce/.test(q) ? ruhig : /standalone/.test(q) ? app : /max-width/.test(q) ? schmal : false, media: q, addEventListener() {}, addListener() {} }));
  setze('MutationObserver', class { constructor(f) { this.f = f; beobachter.push(this); } observe(z, o) { this.ziel = z; this.o = o; } disconnect() {} });
  setze('IntersectionObserver', class { constructor(f) { this.f = f; } observe() { this.f([{ isIntersecting: true }]); } });
  setze('NodeFilter', { SHOW_TEXT: TEXTE, FILTER_ACCEPT: 1, FILTER_REJECT: 2 });
  setze('HTMLElement', { prototype: El }); setze('HTMLDialogElement', El.constructor);
  setze('getComputedStyle', (e) => ({ fontFamily: e.closest('.mono') ? 'ui-monospace, Menlo' : 'sans-serif', overflowX: 'visible', overflowY: 'visible', getPropertyValue: () => '#6fe0a0' }));
  setze('requestAnimationFrame', (f) => globalThis.setTimeout(() => f(Date.now()), 16));
  setze('scrollTo', () => {}); setze('innerWidth', 390); setze('innerHeight', 844);
  setze('open', (url) => { geladen.push(url); });
  // Zeitgeber: nie den Prozess halten, am Ende alle löschen; ein Fehler darin gehört in den Test
  const echtT = globalThis.setTimeout, echtI = globalThis.setInterval;
  const sicher = (f) => (...a) => { try { f(...a); } catch (e) { fehler.push(e); } };
  setze('setTimeout', (f, ms, ...a) => { const t = echtT(sicher(f), (ms || 0) * tempo, ...a); t.unref?.(); zeit.push(t); return t; });
  setze('setInterval', (f, ms, ...a) => { const t = echtI(sicher(f), ms * tempo, ...a); t.unref?.(); zeit.push(t); return t; });
  Object.assign(u.w.navigator, { clipboard: { writeText: async (t) => { kopiert.push(t); } }, standalone: app });
  Object.assign(u.w.history, { pushState(a, b, z) { this.zuletzt = z; }, replaceState(a, b, z) { this.zuletzt = z; } });
  setze('URL', class extends URL { static createObjectURL(b) { geladen.push(b); return 'blob:test'; } static revokeObjectURL() {} });
  u.doc.createTreeWalker = (w, art, filter) => {
    const alle = [...texte(w)].filter((k) => !filter || filter.acceptNode(k) === 1); let i = -1;
    return { currentNode: w, nextNode() { i++; if (i < alle.length) { this.currentNode = alle[i]; return alle[i]; } return null; } };
  };
  u.doc.execCommand = () => true;
  html(u.doc, koerper(pfad), u.doc.body);
  for (const [k, v] of Object.entries(gespeichert)) u.speicher.set(k, v);
  // Wie im Browser: klassisches Skript im globalen Bereich. Der Dateiname sorgt dafür, dass die Abdeckung zählt.
  const lade = (...dateien) => { for (const d of dateien) vm.runInThisContext(lies(d), { filename: join(WURZEL, 'site', d) }); };
  const ende = () => { for (const t of zeit) { clearTimeout(t); clearInterval(t); } for (const [k, d] of vorher) { if (d) Object.defineProperty(g, k, d); else delete g[k]; } for (const k of ['CL', 'I18N', 'DP', '__lage', '__bereit', '__matrix', '__skin']) delete g[k]; };
  return { ...u, lade, ende, beobachter, fehler, kopiert, geladen, $: (s) => u.doc.querySelector(s), $$: (s) => u.doc.querySelectorAll(s) };
}

/** fetch, das Dateien aus site/ liefert (nichts geht ins Netz); fehlende Dateien antworten mit 404. „statt“ ersetzt einzelne Dateien. */
export function lokalesFetch(statt = {}) {
  return async (url) => {
    const rel = String(url).replace(/^\//, '').split('?')[0];
    try {
      const text = rel in statt ? (statt[rel] === null ? lies('fehlt') : JSON.stringify(statt[rel])) : lies(rel);
      return { ok: true, status: 200, json: async () => JSON.parse(text), text: async () => text, headers: { get: () => null } };
    } catch { return { ok: false, status: 404, json: async () => null, text: async () => '', headers: { get: () => null } }; }
  };
}

export const sende = (ziel, art, extra = {}) => { const e = new Ereignis(art, { bubbles: true, ...extra }); ziel.dispatchEvent(e); return e; };
