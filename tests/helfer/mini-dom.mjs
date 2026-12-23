// Kleiner Ersatz für den Browser (nur für Tests): genug DOM, damit die App-Skripte unter node --test laufen
// und ihre Abdeckung zählt. Keine Abhängigkeiten. Jede Testdatei läuft in einem eigenen Prozess.
import { pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';

const REFLEKT = ['id', 'href', 'src', 'alt', 'type', 'lang', 'target', 'rel', 'title', 'placeholder', 'name', 'role'];

class Knoten {
  constructor(doc) { this.ownerDocument = doc; this.parentNode = null; this.kinder = []; this._hoerer = {}; }
  get parentElement() { return this.parentNode && this.parentNode.nodeType === 1 ? this.parentNode : null; }
  get childNodes() { return this.kinder; }
  get children() { return this.kinder.filter((k) => k.nodeType === 1); }
  get firstChild() { return this.kinder[0] || null; }
  get lastChild() { return this.kinder[this.kinder.length - 1] || null; }
  get firstElementChild() { return this.children[0] || null; }
  get textContent() { return this.kinder.map((k) => k.textContent).join(''); }
  set textContent(t) { this.replaceChildren(); if (t !== '' && t != null) this.append(String(t)); }
  _knoten(k) { return k && k.nodeType ? k : new Text(this.ownerDocument, String(k)); }
  appendChild(k) { return this.insertBefore(k, null); }
  insertBefore(k, ref) {
    k = this._knoten(k);
    if (k.nodeType === 11) { for (const x of [...k.kinder]) this.insertBefore(x, ref); return k; }
    if (k.parentNode) k.remove();
    const i = ref ? this.kinder.indexOf(ref) : -1;
    if (i < 0) this.kinder.push(k); else this.kinder.splice(i, 0, k);
    k.parentNode = this;
    return k;
  }
  append(...ks) { for (const k of ks) this.appendChild(k); }
  prepend(...ks) { const ref = this.kinder[0] || null; for (const k of ks) this.insertBefore(k, ref); }
  replaceChildren(...ks) { for (const k of [...this.kinder]) k.parentNode = null; this.kinder = []; this.append(...ks); }
  removeChild(k) { k.remove(); return k; }
  remove() { const p = this.parentNode; if (!p) return; p.kinder.splice(p.kinder.indexOf(this), 1); this.parentNode = null; }
  after(...ks) { const p = this.parentNode; const ref = p.kinder[p.kinder.indexOf(this) + 1] || null; for (const k of ks) p.insertBefore(k, ref); }
  before(...ks) { const p = this.parentNode; for (const k of ks) p.insertBefore(k, this); }
  contains(k) { for (let x = k; x; x = x.parentNode) if (x === this) return true; return false; }
  addEventListener(t, f) { (this._hoerer[t] ||= []).push(f); }
  removeEventListener(t, f) { const l = this._hoerer[t]; if (l && l.includes(f)) l.splice(l.indexOf(f), 1); }
  dispatchEvent(ev) {
    if (!ev.target) ev.target = this;
    for (let x = this; x && !ev._stop; x = x.parentNode || (x === x.ownerDocument ? null : null)) {
      ev.currentTarget = x;
      for (const f of [...(x._hoerer[ev.type] || [])]) f.call(x, ev);
      if (ev.bubbles === false) break;
    }
    if (!ev._stop && ev.bubbles !== false && this.ownerDocument && this.ownerDocument.defaultView) {
      const w = this.ownerDocument.defaultView;
      for (const f of [...(w._hoerer && w._hoerer[ev.type] || [])]) f.call(w, ev);
    }
    return !ev.defaultPrevented;
  }
  *_alle() { for (const k of this.children) { yield k; yield* k._alle(); } }
  querySelectorAll(s) { const t = teile(s); return [...this._alle()].filter((e) => t.some((x) => passt(e, x, this))); }
  querySelector(s) { return this.querySelectorAll(s)[0] || null; }
}

class Text extends Knoten {
  constructor(doc, t) { super(doc); this.nodeType = 3; this.data = t; }
  get textContent() { return this.data; }
  set textContent(t) { this.data = String(t); }
  get nodeValue() { return this.data; }
  set nodeValue(t) { this.data = String(t); }
}

class Fragment extends Knoten { constructor(doc) { super(doc); this.nodeType = 11; } }

class KlassenListe {
  constructor(e) { this.e = e; }
  get _l() { return (this.e.getAttribute('class') || '').split(/\s+/).filter(Boolean); }
  _s(l) { this.e.setAttribute('class', l.join(' ')); }
  add(...k) { const l = this._l; for (const x of k) if (!l.includes(x)) l.push(x); this._s(l); }
  remove(...k) { this._s(this._l.filter((x) => !k.includes(x))); }
  contains(k) { return this._l.includes(k); }
  toggle(k, an) { const hat = this.contains(k); const soll = an === undefined ? !hat : !!an; if (soll) this.add(k); else this.remove(k); return soll; }
  get length() { return this._l.length; }
  toString() { return this._l.join(' '); }
}

class Element extends Knoten {
  constructor(doc, tag, ns) {
    super(doc); this.nodeType = 1; this.localName = tag.toLowerCase(); this.namespaceURI = ns || 'http://www.w3.org/1999/xhtml';
    this.tagName = ns && !ns.endsWith('xhtml') ? tag : tag.toUpperCase();
    this.attribute = new Map(); this.style = { setProperty(k, v) { this[k] = v; }, removeProperty(k) { delete this[k]; } }; this.classList = new KlassenListe(this);
    this.dataset = new Proxy({}, {
      get: (_, k) => (typeof k === 'string' ? this.getAttribute('data-' + k.replace(/[A-Z]/g, (c) => '-' + c.toLowerCase())) ?? undefined : undefined),
      set: (_, k, v) => { this.setAttribute('data-' + k.replace(/[A-Z]/g, (c) => '-' + c.toLowerCase()), v); return true; },
    });
    this.value = ''; this.checked = false; this.open = false; this.disabled = false; this.selected = false;
  }
  getAttribute(n) { return this.attribute.has(n) ? this.attribute.get(n) : null; }
  setAttribute(n, v) { this.attribute.set(n, String(v)); }
  removeAttribute(n) { this.attribute.delete(n); }
  hasAttribute(n) { return this.attribute.has(n); }
  toggleAttribute(n, an) { const soll = an === undefined ? !this.hasAttribute(n) : !!an; if (soll) this.setAttribute(n, ''); else this.removeAttribute(n); return soll; }
  get className() { return this.getAttribute('class') || ''; }
  set className(v) { this.setAttribute('class', v); }
  get hidden() { return this.hasAttribute('hidden'); }
  set hidden(v) { this.toggleAttribute('hidden', !!v); }
  get innerHTML() { return this._html || ''; }
  set innerHTML(h) { this.replaceChildren(); this._html = String(h); }
  get isConnected() { let x = this; while (x.parentNode) x = x.parentNode; return x === this.ownerDocument; }
  get nextElementSibling() { const s = this.parentNode ? this.parentNode.children : []; return s[s.indexOf(this) + 1] || null; }
  get previousElementSibling() { const s = this.parentNode ? this.parentNode.children : []; return s[s.indexOf(this) - 1] || null; }
  matches(s) { return teile(s).some((x) => passt(this, x, null)); }
  closest(s) { for (let x = this; x && x.nodeType === 1; x = x.parentNode) if (x.matches(s)) return x; return null; }
  click() { const ev = new Ereignis('click', { bubbles: true }); this.dispatchEvent(ev); return ev; }
  focus() { this.ownerDocument.activeElement = this; }
  blur() { if (this.ownerDocument.activeElement === this) this.ownerDocument.activeElement = this.ownerDocument.body; }
  scrollIntoView(o) { this.ownerDocument.gescrollt = this; }
  getBoundingClientRect() { return { top: 0, left: 0, width: 0, height: 0, bottom: 0, right: 0 }; }
  getContext() { return leinwand(); }
  toBlob(f) { f({ size: 1, type: 'image/png' }); }
}
for (const n of REFLEKT) Object.defineProperty(Element.prototype, n, { get() { return this.getAttribute(n) ?? ''; }, set(v) { this.setAttribute(n, v); }, configurable: true });

function leinwand() {
  const log = [];
  return new Proxy({ log }, { get: (o, k) => (k in o ? o[k] : (...a) => { log.push([k, ...a]); }), set: (o, k, v) => { o[k] = v; return true; } });
}

export class Ereignis {
  constructor(type, o = {}) { this.type = type; Object.assign(this, o); this.defaultPrevented = false; }
  preventDefault() { this.defaultPrevented = true; }
  stopPropagation() { this._stop = true; }
}

/* Selektoren: Komma-Listen, Nachfahre (Leerzeichen) und Kind (>), je Teil Tag, #id, .klasse, [attr], [attr=v], [attr*=v], [attr^=v], [attr$=v] */
function teile(s) {
  return s.split(',').map((x) => {
    const stufen = []; let rel = ' ';
    for (const t of x.trim().replace(/\s*>\s*/g, ' > ').split(/\s+/)) {
      if (t === '>') { rel = '>'; continue; }
      stufen.push({ rel, teil: zerlege(t) }); rel = ' ';
    }
    return stufen;
  });
}
function zerlege(t) {
  const o = { tag: null, id: null, klassen: [], attr: [] };
  const re = /(^[a-zA-Z][\w-]*|\*)|#([\w-]+)|\.([\w-]+)|\[([\w-]+)(?:([*^$]?=)["']?([^"'\]]*)["']?)?\]/g;
  let m;
  while ((m = re.exec(t))) {
    if (m[1]) o.tag = m[1] === '*' ? null : m[1].toLowerCase();
    else if (m[2]) o.id = m[2];
    else if (m[3]) o.klassen.push(m[3]);
    else o.attr.push([m[4], m[5], m[6]]);
  }
  return o;
}
function einzel(e, o) {
  if (e.nodeType !== 1) return false;
  if (o.tag && e.localName !== o.tag) return false;
  if (o.id && e.getAttribute('id') !== o.id) return false;
  for (const k of o.klassen) if (!e.classList.contains(k)) return false;
  for (const [n, op, v] of o.attr) {
    const a = e.getAttribute(n);
    if (a == null) return false;
    if (op === '=' && a !== v) return false;
    if (op === '*=' && !a.includes(v)) return false;
    if (op === '^=' && !a.startsWith(v)) return false;
    if (op === '$=' && !a.endsWith(v)) return false;
  }
  return true;
}
function passt(e, stufen, wurzel) {
  let i = stufen.length - 1;
  if (!einzel(e, stufen[i].teil)) return false;
  let x = e;
  while (i > 0) {
    const rel = stufen[i].rel; i--;
    if (rel === '>') { x = x.parentNode; if (!x || x === wurzel || !einzel(x, stufen[i].teil)) return false; }
    else { do { x = x.parentNode; } while (x && x !== wurzel && x.nodeType === 1 && !einzel(x, stufen[i].teil)); if (!x || x === wurzel || x.nodeType !== 1) return false; }
  }
  return true;
}

export class Dokument extends Knoten {
  constructor() {
    super(null); this.ownerDocument = this; this.nodeType = 9;
    this.documentElement = this.createElement('html'); this.appendChild(this.documentElement);
    this.head = this.createElement('head'); this.body = this.createElement('body');
    this.documentElement.append(this.head, this.body);
    this.title = ''; this.hidden = false; this.referrer = ''; this.fonts = { ready: Promise.resolve() }; this.activeElement = this.body; this.currentScript = null;
  }
  createElement(t) { return new Element(this, t); }
  createElementNS(ns, t) { return new Element(this, t, ns); }
  createTextNode(t) { return new Text(this, t); }
  createDocumentFragment() { return new Fragment(this); }
  getElementById(id) { return this.querySelector('#' + id); }
}

const LEER = new Set(['img', 'input', 'br', 'meta', 'link', 'hr', 'source', 'path', 'circle', 'line', 'rect']);
const OHNE = new Set(['script', 'style', 'noscript']);
/* Baut aus einfachem HTML Knoten; reicht für die festen Gerüste der Seiten in den Tests. Kommentare, Skripte, Stile und noscript fallen weg.
   Liest Zeichen für Zeichen weiter statt mit einem großen Muster: So bleibt es auch bei kaputtem HTML schnell. */
export function html(doc, quelle, ziel) {
  const stapel = [ziel], ende = (was, ab) => { const k = quelle.indexOf(was, ab); return k < 0 ? quelle.length : k + was.length; };
  let i = 0;
  while (i < quelle.length) {
    const oben = stapel[stapel.length - 1];
    if (quelle.startsWith('<!--', i)) { i = ende('-->', i + 4); continue; }
    const auf = /<(\/?)([\w-]+)/y; auf.lastIndex = i;
    const m = auf.exec(quelle);
    if (!m) {
      const k = quelle.indexOf('<', i + 1), text = quelle.slice(i, k < 0 ? quelle.length : k);
      if (text.trim()) oben.append(text);
      i += text.length; continue;
    }
    i = auf.lastIndex;
    if (m[1]) { stapel.pop(); i = ende('>', i); continue; }
    const tag = m[2], imSvg = oben.namespaceURI && oben.namespaceURI.endsWith('svg');
    const e = imSvg || /^(svg|g|path|line|circle|rect)$/.test(tag) ? doc.createElementNS('http://www.w3.org/2000/svg', tag) : doc.createElement(tag);
    const merkmal = /\s+([\w:-]+)(?:=(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/y;
    for (let a; merkmal.lastIndex = i, (a = merkmal.exec(quelle)); i = merkmal.lastIndex) e.setAttribute(a[1], a[2] ?? a[3] ?? a[4] ?? '');
    const zu = ende('>', i), selbst = quelle[zu - 2] === '/';
    i = zu;
    if (OHNE.has(tag)) { i = ende('>', ende('</' + tag, i)); continue; }
    oben.append(e);
    if (!selbst && !LEER.has(tag)) stapel.push(e);
  }
  return ziel;
}

/* Eine Umgebung: document, window (= globalThis), location, screen, navigator, localStorage, history.
   breite: kurze Bildschirmseite (unter 700 = iPhone). */
export function umgebung({ url = 'https://localhost/index.html', breite = 390, sprachen = ['de-DE'], capacitor = null, fetch = null, lang = '' } = {}) {
  const doc = new Dokument();
  if (lang) doc.documentElement.setAttribute('lang', lang);
  Object.defineProperty(doc.documentElement, 'lang', { get() { return this.getAttribute('lang') || ''; }, set(v) { this.setAttribute('lang', v); }, configurable: true });
  const ort = ortVon(url);
  const speicher = new Map();
  const Sp = class extends Speicher {};   // je Umgebung eigen: Änderungen an Storage.prototype bleiben in diesem Fall
  const w = globalThis;
  const g = {
    document: doc, location: ort, screen: { width: breite, height: breite < 700 ? 844 : 1366 },
    navigator: { languages: sprachen, language: sprachen[0], vibrate: undefined },
    Storage: Sp, localStorage: new Sp(speicher),
    history: { length: 1, back() { this.zurueck = (this.zurueck || 0) + 1; } },
    scrollY: 0, scrollTo() {}, Capacitor: capacitor, window: w,
    Image: class { set src(v) { this._src = v; queueMicrotask(() => (v.includes('fehlt') ? this.onerror && this.onerror() : this.onload && this.onload())); } get src() { return this._src; } },
    File: class { constructor(teile, name, o) { this.name = name; this.type = o && o.type; } },
  };
  if (fetch) g.fetch = fetch;
  for (const [k, v] of Object.entries(g)) Object.defineProperty(w, k, { value: v, configurable: true, writable: true });
  w._hoerer = {};
  w.addEventListener = (t, f) => { (w._hoerer[t] ||= []).push(f); };
  w.removeEventListener = () => {};
  w.dispatchEvent = (ev) => { for (const f of [...(w._hoerer[ev.type] || [])]) f(ev); };
  doc.defaultView = w;
  return { doc, ort, speicher, w };
}

/* localStorage wie im Browser: Methoden auf Storage.prototype. */
class Speicher {
  constructor(m) { Object.defineProperty(this, 'm', { value: m }); }
  get length() { return this.m.size; }
  key(i) { return [...this.m.keys()][i] ?? null; }
  getItem(k) { return this.m.has(k) ? this.m.get(k) : null; }
  setItem(k, v) { this.m.set(k, String(v)); }
  removeItem(k) { this.m.delete(k); }
  clear() { this.m.clear(); }
}

export function ortVon(url) {
  const ort = {
    _u: new URL(url), ersetzt: null, zugewiesen: null,
    get href() { return this._u.href; }, set href(v) { this.zugewiesen = v; },   // Seitenwechsel nur merken: die Seite bliebe ja nicht stehen
    get pathname() { return this._u.pathname; }, get search() { return this._u.search; },
    get hash() { return this._u.hash; }, set hash(v) { this._u.hash = v; queueMicrotask(() => globalThis.dispatchEvent(new Ereignis('hashchange'))); },
    get origin() { return this._u.protocol === 'capacitor:' ? 'capacitor://localhost' : this._u.origin; },
    get hostname() { return this._u.hostname; },
    replace(v) { this.ersetzt = v; }, assign(v) { this.href = v; }, reload() { this.neu = true; },
  };
  return ort;
}

let lauf = 0;
/* Lädt eine Datei des Repos neu (Abfrage-Anhang zwingt eine neue Ausführung); so zählt die Abdeckung. */
/* Klassische Skripte ohne "type": "module" lädt Node als CommonJS und merkt sie sich ohne Abfrage-Anhang: dann aus dem Zwischenspeicher nehmen und neu laden. */
export function laden(datei, { commonjs = false } = {}) {
  if (!commonjs) return import(pathToFileURL(datei).href + '?lauf=' + (lauf++));
  const req = createRequire(import.meta.url), pfad = resolve(datei);
  delete req.cache[pfad];
  return Promise.resolve(req(pfad));
}

export const warten = (ms = 0) => new Promise((r) => setTimeout(r, ms));
