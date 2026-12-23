// Abgleich der eigenen Produktliste und Lagezettel: Vergleichsregeln (RULES.md) an festen Daten, dann die echten Seiten im Browser-Ersatz.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { seite, pause, lies, sende } from './helfer/seite.mjs';

const A = createRequire(import.meta.url)('../site/abgleich.js');
const produkt = (h, p, n = 1, mehr = {}) => ({ h, p, n, neu: 0, rw: 0, cves: [['CVE-2020-0001', '2024-01-01', '2024-01-22']], ...mehr });
const basis = A.vorbereiten({ stand: '2026-12-22', gesamt: 99, produkte: [
  produkt('Microsoft', 'Windows', 5, { neu: 1, rang: [4, 'CVE-2026-0004'], cves: [['CVE-2026-0004', '2026-12-10', null]] }), produkt('Microsoft', 'Exchange Server', 3), produkt('Microsoft', 'Microsoft'),
  produkt('Microsoft', 'Edge'), produkt('Microsoft', 'Outlook'), produkt('Microsoft', 'Internet Information Services (IIS)'), produkt('Apple', 'iOS and iPadOS'),
  produkt('Cisco', 'IOS XE Software'), produkt('Cisco', 'Secure Firewall Management Center (FMC)'), produkt('Cisco', 'Multiple Products', 7),
  produkt('Citrix', 'NetScaler ADC and NetScaler Gateway'), produkt('Citrix', 'Workspace Application and Receiver for Windows'), produkt('Google', 'Chromium V8', 40), produkt('Fortinet', 'FortiOS'),
  produkt('VMware', 'ESXi'), produkt('Progress', 'MOVEit Transfer'), produkt('WordPress', 'Core'), produkt('Android', 'Framework'), produkt('Trend Micro', 'Apex One'),
  produkt('Linux', 'Kernel', 33), produkt('Palo Alto Networks', 'PAN-OS'), produkt('Microsoft', 'SQL Server'), produkt('Oracle', 'Java SE'), produkt('Apache', 'HTTP Server'), produkt('Atlassian', 'Confluence'), produkt('Synology', 'DiskStation Manager (DSM)'),
], enden: [
  { id: 'windows', name: 'Windows', z: [['11-25h2-w', '2027-10-12', ''], ['11-25h2-e', '2028-10-10', ''], ['11-24h2-e-lts', '2029-10-09', ''], ['11-24h2-iot-lts', '2034-10-10', ''], ['10-22h2', '2025-10-14', '2028-10-10'], ['10-21h2-e-lts', '2027-01-12', '']] },
  { id: 'windows-server', name: 'Windows Server', z: [['2012-r2', '2023-10-10', '2026-10-13'], ['2012', '2023-10-10', ''], ['2019', '2029-01-09', '']] },
  { id: 'ios', name: 'Apple iOS', z: [['17', '2025-11-01', '']] }, { id: 'cisco-ios-xe', name: 'Cisco IOS XE', z: [['17.12', '2027-09-30', '']] }, { id: 'ubuntu', name: 'Ubuntu', z: [['22.04', '2027-06-01', '']] },
] });
const pruefe = (t) => A.pruefeZeile(t, basis);
const als = (t) => pruefe(t).treffer.map((p) => p.h + ' ' + p.p);

test('Produkte werden an ihrem Namen erkannt', () => {
  const erwartet = {
    'Windows Server 2019': 'Microsoft Windows', 'windows 11': 'Microsoft Windows', 'Exchange 2019': 'Microsoft Exchange Server', 'IIS 10': 'Microsoft Internet Information Services (IIS)',
    'Cisco IOS XE 17.12': 'Cisco IOS XE Software', 'IOS XE 17': 'Cisco IOS XE Software', 'NetScaler': 'Citrix NetScaler ADC and NetScaler Gateway', 'Citrix Receiver': 'Citrix Workspace Application and Receiver for Windows',
    'Google Chrome': 'Google Chromium V8', 'FortiGate 100F': 'Fortinet FortiOS', 'Broadcom ESXi 8': 'VMware ESXi', 'MOVEit': 'Progress MOVEit Transfer', 'Progress MOVEit': 'Progress MOVEit Transfer',
    'WordPress 6': 'WordPress Core', 'Android 14': 'Android Framework', 'iPhone': 'Apple iOS and iPadOS', 'TrendMicro Apex One': 'Trend Micro Apex One', 'Outlook für Android': 'Microsoft Outlook',
  };
  for (const [zeile, name] of Object.entries(erwartet)) assert.deepEqual(als(zeile), [name], zeile);
});

test('Allgemeine Wörter und fremde Produkte treffen nicht', () => {
  for (const z of ['Firewall', 'Core Switch', 'Zoom für Windows', 'Nextcloud', 'Gateway']) assert.equal(pruefe(z).art, 'leer', z);
  const c = pruefe('Cisco Secure Client');
  assert.equal(c.art, 'hersteller');
  assert.deepEqual(c.firmen, [{ name: 'Cisco', produkte: ['IOS XE Software', 'Secure Firewall Management Center (FMC)'] }]);
  assert.equal(c.sammel[0].n, 7);   // Einträge ohne einzelnes Produkt stehen gesondert dabei
  assert.equal(pruefe('Microsoft Visio').art, 'hersteller');   // „Microsoft Microsoft“ ist kein Produkt
});

test('Support-Ende nur mit Version, Edition nur wenn genannt', () => {
  const ende = (t) => pruefe(t).enden.map((e) => e.version + '|' + e.edition + '|' + e.eol);
  assert.deepEqual(ende('Windows 11 25H2'), ['11 25h2|Home/Pro|2027-10-12', '11 25h2|Enterprise/Education|2028-10-10']);
  assert.deepEqual(ende('Windows 11 Pro 25H2'), ['11 25h2|Home/Pro|2027-10-12']);
  assert.deepEqual(ende('Windows 11 Enterprise 25H2'), ['11 25h2|Enterprise/Education|2028-10-10']);
  assert.deepEqual(ende('Windows 11 24H2 LTSC'), ['11 24h2|LTSC|2029-10-09', '11 24h2|IoT LTSC|2034-10-10']);
  assert.deepEqual(ende('Windows 11'), ['||']);   // System bekannt, Datum nicht: das wird gesagt statt verschwiegen
  assert.deepEqual(ende('Windows 11 Home 23H2'), ['||']);
  assert.deepEqual(ende('Windows 10'), ['10 22h2||2025-10-14']);   // alle normalen Versionen sind ausgelaufen
  assert.deepEqual(ende('Windows 10 LTSC'), ['||']);
  assert.deepEqual(ende('Windows Server 2012 R2'), ['2012 r2||2023-10-10']);
  assert.deepEqual(ende('Cisco IOS XE 17.12'), ['17.12||2027-09-30']);
  assert.deepEqual(ende('Ubuntu 22.04.3'), ['22.04||2027-06-01']);
  assert.deepEqual(ende('Ubuntu'), ['||']);
  assert.deepEqual(ende('PC-17; Windows 11 Pro; 25H2; Müller'), ['11 25h2|Home/Pro|2027-10-12']);   // Version in einer anderen Spalte
});

test('Liste aufräumen und Ergebnisse ordnen', () => {
  assert.deepEqual(A.zeilen('  • Windows 11;\n\nwindows 11\n- Cisco;IOS XE\t17\n123\n'), ['Windows 11', 'Cisco; IOS XE; 17']);
  assert.deepEqual(A.ordne(['Nextcloud', 'Cisco Webex', 'Exchange', 'Windows 11'].map(pruefe)).map((e) => e.zeile), ['Windows 11', 'Exchange', 'Cisco Webex', 'Nextcloud']);
});

test('Listen aus dem Alltag: Kurzformen, alte Namen, Tippfehler und Tabellen werden erkannt', () => {
  const erwartet = {
    'WS2019': 'Microsoft Windows', 'W2K12 R2': 'Microsoft Windows', 'Win11': 'Microsoft Windows', 'Win 10 Pro': 'Microsoft Windows', 'Server 2016 Datacenter': 'Microsoft Windows', 'PC-22 Windows 10 22H2': 'Microsoft Windows',
    'MSSQL 2017': 'Microsoft SQL Server', 'ESX 6.7': 'VMware ESXi', 'vSphere 8': 'VMware ESXi', 'PaloAlto PA-440': 'Palo Alto Networks PAN-OS', 'PANOS 10.2': 'Palo Alto Networks PAN-OS', 'Forti 60F': 'Fortinet FortiOS',
    'Java 8 Update 202': 'Oracle Java SE', 'httpd': 'Apache HTTP Server', 'Apache 2.4': 'Apache HTTP Server', 'RHEL 8': 'Linux Kernel', 'Debian 12': 'Linux Kernel', 'Synology DS920+': 'Synology DiskStation Manager (DSM)',
    'SRV-01; Windows Server 2019; Domain Controller': 'Microsoft Windows', 'exchange2019': 'Microsoft Exchange Server',
  };
  for (const [zeile, name] of Object.entries(erwartet)) assert.deepEqual(als(zeile), [name], zeile);
  assert.deepEqual(als('Windows 11, Exchange 2019, Google Chrome').sort(), ['Google Chromium V8', 'Microsoft Exchange Server', 'Microsoft Windows']);
  assert.equal(pruefe('WS2019').gelesen, '');
  for (const [falsch, gelesen] of [['Exchnage Server 2019', 'exchange server 2019'], ['Micorsoft Windows', 'microsoft windows'], ['Confluense', 'confluence'], ['Fortigat', 'fortigate']]) {
    assert.equal(pruefe(falsch).art, 'kev', falsch);
    assert.equal(pruefe(falsch).gelesen, gelesen);   // wird auf der Seite offen genannt
  }
  for (const z of ['Team Viewer', 'Access Point', 'NAS', 'Hostname; Produkt; Version', 'Safari']) assert.notEqual(pruefe(z).art, 'kev', z);
});

async function mitSeite(pfad, o, skript, fall) {
  const s = seite(pfad, o);
  try { s.lade(skript); await fall(s); assert.deepEqual(s.fehler, []); } finally { s.ende(); }
}

for (const lang of ['de', 'en']) {
  test(`Seite Abgleich: Beispiel, CSV, Leeren (${lang})`, () => mitSeite((lang === 'en' ? 'en/' : '') + 'abgleich/index.html', { lang }, 'abgleich.js', async (s) => {
    s.$('#ag-bsp').click(); await pause(60);
    const text = s.$('#ag-aus').textContent, anzahl = s.$('#ag-text').value.split('\n').length;
    assert.equal(s.$$('.ag-k').length, anzahl);
    assert.equal(s.$$('.ag-z b').reduce((n, b) => n + +b.textContent, 0), anzahl);
    assert.match(text, lang === 'de' ? /angegriffene Lücken im Katalog/ : /attacked flaws in the catalogue/);
    assert.doesNotMatch(text, /undefined|NaN|\[object|Invalid/);
    s.$('#ag-text').value = '=HYPERLINK("x") Windows\nCisco Webex'; sende(s.$('#ag-form'), 'submit'); await pause(60);
    s.$('.ag-csv').click();
    const csv = await s.geladen.at(-1).text();
    assert.ok(csv.includes(`"'=HYPERLINK(""x"") Windows"`), 'Formeln aus der Liste werden in der CSV entschärft');
    // Nichts gefunden darf nie wie eine Entwarnung klingen, und dass keine Versionen verglichen werden, steht direkt über den Ergebnissen
    s.$('#ag-text').value = 'DATEV\nExchnage Server 2019'; sende(s.$('#ag-form'), 'submit'); await pause(40);
    assert.match(s.$('.ag-warn').textContent, lang === 'de' ? /keine Versionen.*keine Entwarnung/ : /not versions.*not an all-clear/);
    assert.match(s.$('.ag-leer').textContent, lang === 'de' ? /^DATEVnicht gefundenKeine Entwarnung/ : /^DATEVnot foundNot an all-clear/);
    assert.match(s.$('.ag-gelesen').textContent, /exchange server 2019/);
    // Lange Listen: nichts fällt still weg
    s.$('#ag-text').value = Array.from({ length: 2300 }, (_, i) => 'Gerät ' + i).join('\n'); sende(s.$('#ag-form'), 'submit'); await pause(lang ? 1500 : 0);
    assert.equal(s.$$('.ag-k').length, 100);
    assert.match(s.$$('.ag-warn')[1].textContent, /300/);
    s.$$('.ag-csv').at(-1).click();
    assert.equal(s.$$('.ag-k').length, 2000);
    s.$('#ag-text').value = ''; sende(s.$('#ag-form'), 'submit'); await pause(30);
    assert.equal(s.$$('.ag-k').length, 0);
    s.$('#ag-leer').click();
    assert.equal(s.$('#ag-aus').textContent, '');
  }));
}

test('Seite Abgleich: lädt nur die Vergleichsdatei und meldet, wenn sie fehlt', () => {
  const abrufe = [];
  return mitSeite('abgleich/index.html', { fetch: async (u) => { abrufe.push(u); return { ok: false, status: 503 }; } }, 'abgleich.js', async (s) => {
    s.$('#ag-text').value = 'Windows 11'; sende(s.$('#ag-form'), 'submit'); await pause(40);
    assert.match(s.$('#ag-aus').textContent, /nicht laden/);
    assert.deepEqual(abrufe, ['/data/abgleich.json']);
    assert.equal(s.speicher.size ?? 0, 0);
  });
});

test('Abgleich enthält keinen anderen Weg nach draußen und keinen Speicher', () => {
  const t = lies('abgleich.js');
  assert.equal(t.match(/fetch\(/g).length, 1);
  assert.doesNotMatch(t, /localStorage|sessionStorage|sendBeacon|XMLHttpRequest|WebSocket|cookie/);
});

test('Lagezettel: Link kopieren', () => mitSeite('lagezettel/index.html', {}, 'lagezettel.js', async (s) => {
  assert.equal(s.$('#lz-teilen').hidden, false);
  s.$('#lz-teilen').click(); await pause(5);
  assert.match(s.kopiert[0], /\/lagezettel\/$/);
}));
