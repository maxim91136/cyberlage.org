(function () {
  "use strict";
  var L = "de";
  /* Die Sprache hängt an der Adresse: / ist Deutsch, /en/ ist Englisch (eigene Seite mit hreflang), damit Suchmaschinen beide Fassungen getrennt sehen.
     Nebenseiten ohne eigene englische Adresse (Hinweise, Impressum) folgen der zuletzt gewählten Sprache. Die Browsersprache entscheidet nichts. */
  var EN_PFAD = /^\/en(\/|$)/.test(location.pathname), START = EN_PFAD || /^\/(index\.html)?$/.test(location.pathname);
  if (START) { L = EN_PFAD ? "en" : "de"; try { localStorage.setItem("lang", L); } catch (e) { } }
  else { try { var g = localStorage.getItem("lang"); if (g === "de" || g === "en") L = g; } catch (e) { } }

  // Englische Texte für Elemente mit data-t (Deutsch steht im HTML). Nur eigene, feste Texte.
  var EN = {
    skip: "Skip to content",
    g_sum: "New here? How to read this page",
    ez_h1: "What you see", ez_t1: "Level", ez_d1: "The overall situation from 0 to 100 in five levels, from calm to exceptional. It shows whether there is more activity than usual.",
    ez_t2: "Conclusion", ez_d2: "Why the level is where it is and what to patch first.",
    ez_t3: "Components", ez_d3: "The ten individual signals behind the gauge, each with source, date and rule.",
    ez_h2: "You are looking for", ez_q1: "Today's situation", ez_a1: "Level and conclusion",
    ez_q2: "What to patch first, and by when", ez_a2: "Patches and dates", ez_q5: "Whether your own products are among them", ez_a5: "Check against your product list",
    ez_q3: "What became known in the last days", ez_a3: "New and history",
    ez_q4: "How reliable the figure is", ez_a4: "Signals, sources, method",
   
    ez_geraet: "On a phone the page is a quick view. For detail and comparison, a tablet or desktop works better.",
    g_faq: "▸ More questions and answers (FAQ)",
    n_termine: "/dates", n_leben: "/lifecycles", lz_h: "## lifecycles: end of support", lz_intro: "<p>Until when vendors still supply a system with security updates. After end of support there are no more patches (except in paid extended support).</p><p>Colour by time left: already ended, under 6 months, under 12 months, longer.</p>", t_h: "## dates: patch calendar", t_intro: "The next patch dates of the big vendors, calculated from their published rules. So you know in advance when to plan maintenance windows and time.",
    t_quelle: "<p>How the dates come about:</p><ul class='txt-liste'><li><b>Microsoft, Adobe, SAP:</b> usually on the second Tuesday of the month, Microsoft usually at 18:00 UTC.</li><li><b>Oracle:</b> on the third Tuesday. In January, April, July and October as a Critical Patch Update, in the other months as a Critical Security Patch Update. Oracle announces each date on the Thursday before.</li><li><b>Out-of-band updates</b> cannot be predicted and appear in the ticker.</li></ul><p>Dates without guarantee, the vendor's page is authoritative.</p>",
    g_lage: "STATUS", g_handeln: "ACT", g_belege: "EVIDENCE",
    bl_h: "# part 3 · evidence: log & reports", bl_intro: "What the site documents: the log records every level change of the gauge, the reports sum up month, quarter and year.", tl_h: "# part 1 · situation", tl_intro: "How tense is the global cyber situation? The Dreier Gauge measures it as one score from several components, the signals and the history back it up.", sw_h: "# part 2 · act: flaws & patches", sw_intro: "Which flaws to close first, and with which patch. Only flaws with an available patch are ranked; attacked flaws without a patch are listed separately below.", s_patches: "Patches", s_termine: "Patch calendar", s_kev: "Exploited (KEV)", s_neu: "New flaws", s_lage: "Components & radar", s_sig: "Signals", s_rueck: "History",
    sw_1: "reported", sw_1t: "new flaws, warnings, forecast", sw_2: "attacked", sw_2t: "proven exploited (KEV)", sw_3: "patch", sw_3t: "what first, with which update",
    beta: "",
    n_rueck: "/history", n_logbuch: "/log", n_berichte: "/reports", n_neu: "/new", n_radar: "/radar", n_signale: "/signals", n_abo: "/subscribe",
    tab_ausblick: "Forecast",
    tab_kev: "KEV catalog", i_quellen: "Sources", i_begriffe: "Terms", i_methode: "Method", i_hinweise: "Notes", n_skins: "/skins", sk_klar: "Clean", sk_klar_d: "The site as everyone gets it.", sk_alarm_d: "Red warning colours.", sk_matrix_d: "Green character rain.", sk_drive_d: "Neon horizon with a grid floor.", sk_dezent: "subtle", sk_kraeftig: "strong", sk_fuss: "Looks only. Your browser remembers the choice.", sk_papier_d: "Light and calm, for printing.", sk_kontrast_d: "Black and white, larger text, no effects.", sk_seismo_d: "Chart paper with a needle trace.", sk_bernstein_d: "Old amber screen.", sk_bauplan_d: "White lines on blue.", sk_lz_d: "Control room with radar.", sk_8bit_d: "Eighties home computer.",
    h_lbl: 'as of <span id="stand">…</span>',
    h_laie: "A weather report for cyberattacks: one number from 0 to 100 shows every day whether it is calm or whether you should patch first.",
    h_titel: "A cyber threat seismograph. <br>Worldwide, rule-based, openly sourced.",
    h_lead: "The Dreier Gauge is a rule-based indicator of how tense the international cyber situation is. It condenses ten publicly available observations on exploitation, warnings, attack activity and external assessments into a value from 0 to 100. It does not count individual attacks, is not a probability of being attacked and predicts nothing.", h_lead2: "A score of its own by Dreier Labs, no statement about any one country or sector. Made for everyone who protects systems, from the admin to the security team.",
    tg_btn: "Subscribe to the Telegram channel",
    nm_k_alle: "All links ▸",
    eb_btn: "Embed the gauge: copy code", eb_txt: "a small image with level, value and date for an intranet or wiki. It is renewed with every data run.", eb_bild: "View image",
    al_btn: "Quiet feed: copy the address",
    al_txt: "only new ransomware alerts and monthly reports, no daily noise. By e-mail: feed services such as Feedly, Inoreader or Blogtrottr can send feeds as e-mail on request; Cyberlage stores no addresses for this.",
    rss_btn: "Copy the RSS feed address",
    rss_txt: "paste it into your feed reader (Feedly, Inoreader, NetNewsWire), no account needed.",
    tg_txt: "one daily report; instant messages only for a level change or a ransomware alert.",
    h_lage: "Current situation",
    l_wie: "how the dreier gauge is calculated",
    l_menge: "Since mid-2026, vendors and agencies have been reporting many times more flaws: Microsoft counted 72 in December 2025 and 1,329 in December 2026 (as of 10 Dec 2026). Components that count reports therefore sit above their thresholds for good. The gauge reflects that.",
    l_stufe: "dreier gauge · worldwide", l_lade: "Loading data",
    l_7: "KEV new · 7 days", l_30: "KEV new · 30 days", l_ges: "KEV catalog total",
    l_kev: "<strong>KEV</strong> stands for <em>Known Exploited Vulnerabilities</em>: a list by the US cybersecurity agency <strong>CISA</strong> of flaws that are proven to be exploited by attackers. The KEV count is one component of the gauge.",
    r_h: "## history", i_faq: "faq", l_verk2: "The conclusion drawn from it", l_tempo: "For comparison: the pace", l_tempo2: "· own signal in the radar, not part of the gauge", n_patches: "/patches", p_h: "## patches: what first, with what", p_intro: "What vendors patched recently, with figures and a rating by fixed rules. This site does not manage patches and does not rate severity itself: severity and exploitation come from the vendors.", n_intro: "<p>What became known in the last days:</p><ul class='txt-liste'><li>exploited vulnerabilities (KEV = Known Exploited Vulnerabilities, at CISA and the EU)</li><li>warnings of the BSI (CERT-Bund)</li><li>a forecast for new flaws</li></ul><p>Each tab names its source, period and date.</p>", l_faq: "▸ New here? Questions and answers (FAQ)",
    f1q: "What is the Dreier Gauge?", f1a: "<p>A score of its own, not a standard or norm. It combines several components into one number from 0 to 100 and derives one of five levels from it: calm, unremarkable, tense, high or exceptional.</p><p>50 means the rule thresholds of the components are reached on average. It measures activity and signals, not the number of attacks, and predicts nothing.</p>",
    l_umbau: "⚠ Work in progress: the Dreier Gauge is being reworked. Components and value may still change.",
    rd_einzel: "Groups and individual values", rd_roh: "Raw values, rules and sources of the ten components",
    k_bau: "## components", k_wie: "## how the gauge arises", k_ms: "Microsoft patch day", k_edge: "Browsers", k_kp: "Known issues after updates", nm_p6: "Known issues", k_hs: "Linux distributions", k_hv: "Vendors: Cisco, Fortinet, Palo Alto, VMware, Ivanti, Mozilla, Apple", s_wie: "How the gauge arises",
    k_zuerst: "This week first", k_bereich: "Under attack, by area",
    f_dank: "Thanks to everyone whose open data makes this site possible: CISA, ENISA, BSI and CERT-Bund, NCSC-NL, SANS ISC, FIRST (EPSS), NIST (NVD), RansomLook, Microsoft, Red Hat, SUSE, Canonical, Debian, AlmaLinux, Rocky Linux, Amazon and Cisco.",
    f_lizenz: "Licences where the source states one; counted and summarised: <a href='https://www.ransomlook.io/about' rel='noopener'>RansomLook</a> and Red Hat under <a href='https://creativecommons.org/licenses/by/4.0/' rel='noopener'>CC BY 4.0</a>, NCSC-NL under <a href='https://data.overheid.nl/dataset/ncsc-beveiligingsadviezen' rel='noopener'>CC0</a>. DShield: SANS Technology Institute, <a href='https://isc.sans.edu' rel='noopener'>Internet Storm Center</a>.",
    i_andere: "other situation pictures", i_andere_n: "Other situation pictures",
    an_intro: "<p>The BSI Cyber Index, the SANS Infocon and the DShield data of the SANS Internet Storm Center are already part of the Dreier Gauge, three of its ten components.</p><p>The offerings here are not included: they measure something else or at a different pace, and are worth reading alongside.</p>",
    an_bsi: "Official figure for Germany from attack surface, threat and impact (2024 = 100). Published in the annual report, with quarterly values. It is one component of the Dreier Gauge.",
    an_tacho: "Attacks on Deutsche Telekom's honeypots in real time, worldwide. Shows attack activity from a different sensor network than the DShield component of the Dreier Gauge; without a level and without an action part.",
    an_sans: "Daily status “Infocon” and analyses from a worldwide sensor network. The Infocon is one component of the Dreier Gauge.",
    an_swiss: "Annual report on the threat situation in Switzerland, for trends, without daily values.",
    an_wir: "<p>What the Dreier Gauge does differently:</p><ul class='txt-liste'><li>daily instead of yearly</li><li>one score under open rules</li><li>worldwide instead of national</li><li>with a three-year look back</li><li>with a part that says what to patch first</li></ul><p>It mainly measures advisories and warnings. Attack activity enters through two components (DShield and ransomware).</p>",
    i_begr: "why the model is built this way", i_begr_n: "Rationale",
    bg_intro: "<p>Every setting in the Dreier Gauge is a decision. This is the short version of why it was made and what a check against three years of data shows (25 Nov 2023 to 25 Nov 2026).</p><p>The full version with all figures is in the <a href=\"/RULES.md\">rules</a> (German).</p>",
    bg_1k: "Ratio to threshold.", bg_1: "The components have different units. Only the ratio to their own threshold makes them comparable. The eight components with an archive were each above their threshold on 25 to 33 percent of days.",
    bg_2k: "Threshold at the top quarter.", bg_2: "“Notable” means higher than on three out of four days of its own history. This is robust against single outliers. The top quarter is a common choice, not a law of nature. The BSI Cyber Index and SANS Infocon have no archive; their marks are fixed by hand.",
    bg_3k: "Cap at 2.0.", bg_3: "A single outlier should not determine the gauge. Without the cap the gauge would have deviated by up to 35 points on single days.",
    bg_4k: "Groups.", bg_4: "What measures the same thing sits in the same group. EU KEV and KEV count move almost identically (correlation 0.99 over 36 months), CERT-Bund and NCSC-NL similarly (0.72). The group limits this overlap but does not remove it. The two KEV catalogues deliberately stay separate, so that the European view counts on its own and not only a US source.",
    bg_5k: "Equal weight per group.", bg_5: "There is no sound basis for a different weighting. Equal weight is the assumption with the fewest preconditions.",
    bg_6k: "Does the gauge depend on a single component?", bg_6: "<p>Leaving out one of the eight components with an archive changes the gauge by 1 to 3 points on average. On 78 to 92 percent of days it stays in the same level.</p><p>Every group has at least two components. With all ten, BSI and SANS weigh heavily in the stored days: without either one the gauge would differ by about 6 points.</p>",
    bg_extk: "External assessments count.", bg_ext: "Next to the counts stands the judgement of specialists, with the BSI also a German official view. The BSI Cyber Index is an annual value and stays the same until the next report: it works as background, not as a daily measurement. On 28 December 2026 it contributed 8.9 of 73 points.",
    bg_deckelk: "A component permanently at the cap.", bg_deckel: "CERT-Bund was at the upper limit on all 34 days from 25 November to 28 December 2026. The threshold stays: it comes from the reference period and is not raised just because values are high. It is reviewed on the dates in the review calendar.",
    bg_weltk: "Worldwide.", bg_welt: "What is observed is international: exploited flaws in products used worldwide, an internationally distributed sensor network and the leak sites of ransomware groups. Worldwide does not mean complete: the warnings and assessments come from the US and Europe.",
    bg_8k: "Test with separate periods.", bg_8: "<p>Thresholds derived from the first two years only and tested on the third: the course of the gauge stays almost the same (correlation 0.99; 1.00 would be identical). Its level would be 7 points higher on average, though.</p><p>The reason is a jump in 2026 in everything that counts flaws, advisories and ransomware posts. CERT-Bund was above the earlier threshold on 92 percent of days.</p><p>So the gauge measures deviation from a reference period. That is why the thresholds stay fixed and are only reviewed at the dates in the review calendar.</p>",
    bg_7k: "Limits.", bg_7: "There is no independent measurement of the true threat against which the gauge could be calibrated. One can only check whether it is internally consistent. The sources do not cover all world regions, and the gauge cannot reliably tell more reports from more attacks.",
    l_rw: "of these with ransomware",
    br_h: "## reports", br_alle: "<a href=\"/en/bericht/\">All reports as separate pages</a>", br_intro: "The Dreier Gauge per completed month, quarter and year: average, high and low, level changes, the components and the logbook entries of the period.", br_monat: "Month", br_quartal: "Quarter", br_jahr: "Year", br_wahl: "Period",
    lb_h: "## logbook", lb_intro: "What has been recorded: findings with their evidence, level changes and changes to the model. Entries stay, even when the situation changes.",
    f1cq: "Why is it called the “Dreier” gauge?", f1ca: "The name comes from Dreier Labs, the project behind Cyberlage, and has nothing to do with the number of levels: the gauge has five levels (calm, unremarkable, tense, high, exceptional).",
    f1bq: "What is it made of?", f1ba: "<p>From ten components in four groups:</p><ul class='txt-liste'><li><b>Exploitation:</b> KEV count (new in the CISA catalog, 30 days), pace to KEV (how fast new flaws are exploited), EU KEV (newly reported as exploited) and Microsoft (exploited flaws in the latest patch day).</li><li><b>Warnings:</b> CERT-Bund (new critical and high advisories, 30 days) and NCSC-NL (new advisories, 30 days).</li><li><b>Attack activity:</b> DShield (attacking sources per day in the worldwide sensor network of the SANS Internet Storm Center) and ransomware (new victim posts on the attackers' leak sites in 30 days, counted by RansomLook).</li><li><b>External assessments:</b> BSI Cyber Index and SANS Infocon.</li></ul><p>Each component is measured against its own threshold: for eight it is the top quarter of their own history, for the BSI Cyber Index and SANS Infocon a fixed mark. Averaged within each group first, then across groups. 50 means the thresholds are reached on average. The components are not independent of each other; CISA KEV and EU KEV in particular overlap heavily.</p>",
    f2q: "Where does the data come from?", f2a: "<p>From public sources, fetched daily: CISA KEV, CVE list, EU KEV (ENISA), Microsoft MSRC, CERT-Bund, NCSC-NL, BSI Cyber Index, SANS ISC (Infocon and DShield) and RansomLook.</p><p>All ten components feed the score. Every value names its source and date.</p>",
    f3q: "What are KEV and CISA?", f3a: "<p>CISA is the US cybersecurity agency. KEV (Known Exploited Vulnerabilities) is its catalog of vulnerabilities with proven exploitation in the wild.</p><p>Being listed means exploited in practice, not just theoretically dangerous. That sets the KEV apart from a CVSS severity and an EPSS probability.</p><p>Limitation: it is the US view, and only what CISA adds counts.</p>",
    f4q: "What are the thresholds, and who sets them?", f4a: "<p>There are no official or standardised thresholds. We set them ourselves from the distribution of the 30-day count over 36 months.</p><p>Example KEV count: the 75th percentile (25 entries) gives “elevated”, the 90th percentile (32) gives “high”. If at least 5 of the entries are used in ransomware campaigns, the component's level goes up by one. The other components have fixed rules of their own (RULES.md).</p><p>The values are fixed, documented with reasons in config/regeln.json and re-checked by hand. Every change is visible in the repo history. Objections are welcome as an issue on GitHub.</p>",
    f5q: "Does “high” mean I am being attacked?", f5a: "<p>No. The level applies in general, not to a sector or an organisation, and it predicts nothing.</p><p>Whether a flaw affects you depends on your own inventory. That is what the list of newly added entries under “new” is for.</p>",
    f6q: "What is the weakness of this method?", f6a: "<p>The scale is relative and follows the sources: if CISA becomes more active overall, the KEV count hits its marks more often without the situation changing in an absolute sense.</p><p>Hence the long 36-month basis and the manual re-check. Also, the score only counts what is reported, not what is exploited undetected.</p>",
    f7q: "How reliable is the score?", f7a: "<p>It is a model of its own, not an official measure. The components cover different periods and mix measurements with assessments. All count equally; this weighting is not yet justified.</p><p>The level limits (35, 50, 64, 80) were confirmed on 10 Dec 2026 after two weeks live and are aligned with the KEV count over the last 36 months.</p><p>The daily value of the full gauge has been stored since 25 November 2026, the history before that is back-calculated from archive data. After about 90 days we derive the limits anew from its own distribution. Until then the gauge is an overall impression, not an objective measure.</p>",
    f8q: "What do the forecast and EPSS mean?", f8a: "<p>The forecast shows vulnerabilities not yet in the KEV that EPSS (FIRST) rates as likely to be exploited soon.</p><p>It does not influence the level. The site checks it itself: the hit rate appears once enough forecasts are 30 days old.</p>",
    r_pegel: "KEV count over time", h_blau: "BLUE TEAM", h_rot: "RED TEAM", h_motto: "For everyone who defends systems, from the admin to the security team.", i_pruef: "check calendar", i_pruef_t: "<p>Hand-maintained entries can go stale, so each carries a check date. On every run a script reports when a deadline has passed or a link is no longer reachable. The content is checked by a person.</p><p>Deadlines: 330 days for annual entries, 90 days for reasons, 183 days for the thresholds. <a href='/RULES.md'>All rules</a></p>", r_rscore: "Dreier Gauge over time · 3 years", n_h: "## new",
    rd_h: "## radar", rd_intro: "Our own measurements from open data, next to the assessments of other bodies. None of it feeds into the level.",
    kev_kurz: "<strong>KEV</strong> = <em>Known Exploited Vulnerabilities</em>: the list by the US agency CISA of flaws that are proven to be exploited in attacks already. An entry means: not just possible, but real. More under “how the gauge is built” and in the glossary.", rd_kon_h: "Components of the Dreier Gauge", rd_kon_n: "Each component follows a fixed <a href='/RULES.md'>rule</a>. The dashed ring is the threshold: the further out a point lies, the stronger the reading. The gauge above is the mean of these.",
    rd_zeit_h: "How fast is a vulnerability reported as exploited?", rd_tr_h: "Hit rate of the forecast", rd_eu_h: "EU-KEV and CISA KEV",
    aw_h: "## attacker view: how the opponent thinks", rd_sig_h: "## signals", rd_sig_intro: "Each component once, ordered by group, with value, threshold, rule and period. Measurements are counts from open raw data, assessments are judgements by other bodies.", rd_g_score: "In the Dreier Gauge: the ten components with their threshold", rd_g_ktx: "For orientation only: no threshold, not in the score", l_verk: "Built from these components", rd_det: "Explanations: hit rate and EU comparison", rd_vgl_n: "The sources measure different things. When several point the same way, that is a stronger signal than one alone.",
    rd_warum_h: "Documented reasons for the pace", rd_warum_n: "This is the long-term background, not today's level. Maintained by hand, each with a source and check date. This site does not measure geopolitical tension.",
    n_sub: 'Exploited vulnerabilities of the last <span id="fenster">30</span> days, newest first. The filter runs only in your browser.',
    n_filter: "Filter by vendor, product or CVE", n_ph: "e.g. microsoft, fortinet, CVE-2026",
    th1: "Added", th2: "Vendor", th3: "Product", th5: "Due date (CISA)",
    n_q1: "Source: CISA KEV (CC0 1.0). The due date applies to US federal agencies and is only a guide. Links lead to the NIST CVE page (NVD). No attack details.",
    n_q2: "Source: CERT-Bund, the computer emergency team of the <strong>BSI</strong> (German Federal Office for Information Security), via wid.cert-bund.de. Only title, severity, date and link are reused; the texts are at the BSI. No indication of any cooperation with the BSI.",
    n_q3: "Source: EU Vulnerability Database (EUVD) of <strong>ENISA</strong>, the EU Agency for Cybersecurity. The licence is not explicitly clarified, so only ID, CVE, vendor and link are shown.",
    n_q4: "<p><b>Forecast, not part of the level.</b> The probability comes from <strong>EPSS</strong> (Exploit Prediction Scoring System, FIRST). It estimates whether a new flaw will be exploited in the next 30 days: an estimate, not a finding.</p><p>Listed are new CVEs of the last days that are not yet in the KEV. Publication date and CVSS score from the NVD. More on EPSS: <a href='https://www.first.org/epss' target='_blank' rel='noopener'>first.org/epss</a>.</p><p>This product uses data from the NVD API but is not endorsed or certified by the NVD.</p>",
    i_qtxt: "From CERT-Bund (BSI) we show only title, severity, date and link, always with the source. The texts are at the BSI.",
    i_dl: "<dt>Dreier Gauge (Dreier-Pegel)</dt><dd>A score of its own from 0 to 100 in five levels, built from ten components. It shows the situation, it predicts nothing.</dd>" +
      "<dt>Component</dt><dd>A single signal behind the gauge, for example the number of new KEV entries. Every component has a fixed rule, a source and a date.</dd>" +
      "<dt>Threshold</dt><dd>The value from which a component counts as elevated. Mostly the upper quarter of its own history; the BSI Cyber Index and SANS Infocon have fixed marks.</dd>" +
      "<dt>Percentile</dt><dd>The value below which a given share of all measurements lies. The 75th percentile marks off the upper quarter.</dd>" +
      "<dt>Median</dt><dd>The middle value: half of the measurements lie below it, half above.</dd>" +
      "<dt>Pace to KEV</dt><dd>How many days pass between a flaw being published and its entry in the KEV list. The shorter, the faster flaws are exploited.</dd>" +
      "<dt>Vulnerability</dt><dd>A flaw in software or hardware through which attackers can gain access or cause damage.</dd>" +
      "<dt>Exploit</dt><dd>Code or a method that actually uses a vulnerability. “Exploited” means the attack is proven, not just possible.</dd>" +
      "<dt>CVE</dt><dd>The worldwide standard identifier of a vulnerability, for example CVE-2026-12345.</dd>" +
      "<dt>CVSS</dt><dd>The severity of a vulnerability on a scale from 0 to 10. It says how bad a flaw can be, not whether it is exploited.</dd>" +
      "<dt>KEV</dt><dd>Known Exploited Vulnerabilities: flaws that are proven to be exploited in attacks.</dd>" +
      "<dt>EPSS</dt><dd>Exploit Prediction Scoring System: an estimate of how likely a vulnerability is to be exploited in the next 30 days. A probability, not proof.</dd>" +
      "<dt>FIRST</dt><dd>Forum of Incident Response and Security Teams, the international association of security teams. Maintains CVSS and EPSS.</dd>" +
      "<dt>CISA</dt><dd>Cybersecurity and Infrastructure Security Agency, the US cybersecurity agency. Maintains the KEV list.</dd>" +
      "<dt>BSI / CERT-Bund</dt><dd>The German Federal Office for Information Security and its computer emergency team. They warn about vulnerabilities in Germany.</dd>" +
      "<dt>BSI Cyber Index</dt><dd>A figure from the BSI situation report for Germany. It combines attack surface, threat and damage in one number, with 2024 = 100. We take the annual value over as an external component and do not rate it ourselves.</dd>" +
      "<dt>NCSC-NL</dt><dd>The National Cyber Security Centre of the Netherlands. Publishes warnings about vulnerabilities.</dd>" +
      "<dt>ENISA / EUVD</dt><dd>The EU Agency for Cybersecurity and its vulnerability database (European Union Vulnerability Database).</dd>" +
      "<dt>NVD</dt><dd>National Vulnerability Database of the US institute NIST, the place to find details on a CVE.</dd>" +
      "<dt>MSRC</dt><dd>Microsoft Security Response Center. Publishes Microsoft's security updates and flags which flaws are already exploited.</dd>" +
      "<dt>SANS ISC / Infocon</dt><dd>The Internet Storm Center of the SANS Institute. The Infocon is its warning level for the internet in four colours: green, yellow, orange, red.</dd>" +
      "<dt>DShield</dt><dd>The sensor network of the SANS ISC. It collects scanning and attack activity from the internet.</dd>" +
      "<dt>RansomLook</dt><dd>A service that counts what ransomware groups publish on their leak sites. These are claims by the attackers, not confirmed cases.</dd>" +
      "<dt>Ransomware</dt><dd>Malware that encrypts data to extort a ransom.</dd>" +
      "<dt>Patch</dt><dd>A vendor update that closes a vulnerability.</dd>" +
      "<dt>Patch Day</dt><dd>The fixed monthly date on which big vendors such as Microsoft, Adobe and SAP publish their security updates, usually the second Tuesday.</dd>" +
      "<dt>Out-of-band</dt><dd>An update outside the regular Patch Day. It cannot be planned and is usually urgent.</dd>" +
      "<dt>End of support</dt><dd>The point from which a vendor no longer supplies security updates. After that, flaws stay open, except in paid extended support.</dd>" +
      "<dt>LTSC</dt><dd>Long-Term Servicing Channel: a Windows edition with especially long support, meant for fixed-purpose systems.</dd>",
    i_grid: '<div class="panel pad"><strong>Published data only</strong><p class="dim">We do not know what is in use where, and we do not claim to.</p></div>' +
      '<div class="panel pad"><strong>Better blank than a guess</strong><p class="dim">If a sourced value is missing, it says “no data”.</p></div>' +
      '<div class="panel pad"><strong>Open rules</strong><p class="dim">Window, thresholds and derivation are in the <a href="/RULES.md">rules</a>.</p></div>',
    f_fuss: 'A project by <a href="https://dreierlabs.com">Dreier Labs™</a>. Private project, not an official body. It is made without commission from and without involvement of the BSI or any other authority. No warranty.',
    f_abo: '<span class="fl">Read daily:</span> <span class="fi"><a href="https://t.me/cyberlage_org" rel="noopener">Telegram channel</a></span><span class="fi">RSS feed in the /subscribe menu</span><span class="fi"><a href="/en/patchen/">What to patch first?</a></span><span class="fi"><a href="/en/abgleich/">Does this affect me?</a></span><span class="fi"><a href="/en/lagezettel/">Briefing sheet</a></span><span class="fi"><a href="/en/patch-day/">Patch Day review</a></span>',
    f_links: '<span class="fi"><a href="/impressum.html">legal notice</a></span><span class="fi"><a href="/hinweise.html">notes &amp; privacy</a></span><span class="fi"><a href="/LICENSE">licence</a></span>',
    top: "Back to top",
    // hinweise.html
    nm_l4: "One-page briefing to print", nm_p7: "Does this affect me?", ag_b: "Does this affect me?", ag_t: "Paste your product list and compare it with the attacked flaws. Stays in your browser.", lz_b: "One-page briefing", lz_t: "Today's situation on one A4 page, to print and pass on.",
    nm_l1: "Gauge and summary", nm_l3: "Components", nm_l2: "How the gauge is built", nm_s1: "In the gauge: the ten components", nm_s2: "For context only", nm_r1: "Gauge over time", nm_r2: "KEV count over time", nm_r3: "Pace to exploitation", nm_r4: "Reasons for the pace", nm_p1: "First this week", nm_p2: "Microsoft Patch Day", nm_p3: "Browsers", nm_p4: "Vendors", nm_p5: "Linux distributions", hw_bf_h: "Accessibility", hw_bf1: "The site should be usable by as many people as possible. It is checked automatically on every change and once a day, with axe-core against the WCAG 2.2 guidelines, levels A and AA. The current result is shown in the <a href=\"https://dreierlabs.com/en/audit/#dl360-cyberlage.org\">Dreier 360 Seal</a> (access area).", hw_bf2: "An automated check finds only part of the barriers. The site has not been tested with real screen readers, and no manual audit has been carried out.", hw_bf3: "Found a barrier? Please report it to <a href=\"mailto:kontakt@cyberlage.org\">kontakt@cyberlage.org</a>.", hw_dom: "The addresses cyberlage.com and cyberplage.org belong to the project and redirect to cyberlage.org.", hw_titel: "Notes and privacy", hw_anbieter: "This site is operated by Steve Dreier (Dreier Labs). Full details are in the <a href='impressum.html'>legal notice</a>. This page was last updated on 29 November 2026. The German version is authoritative.", hw_h1: "## notes", hw_a_h: "What this site is", hw_l1: "Cyberlage is a private project of Dreier Labs and not an official body. It is made in private time, without commission from and without involvement of the BSI, any other authority or the vendors named.", hw_l2: "The site analyses publicly available sources automatically and under open rules. It is general information. It does not replace warnings from the BSI or a CERT, is not advice for an individual case and is not a check of your systems.", hw_b_h: "Accuracy and liability", hw_b1: "The content is prepared with care. Sources can still be wrong, incomplete or late, and automatic analysis can contain errors. The notices of the vendors and authorities we link to are always authoritative.", hw_b2: "What you patch, when and how is your own decision, checked against your own inventory. The site does not know your systems.", hw_b3: "Use is free of charge and non-binding. It does not create a contract or an advisory relationship. Statutory liability remains unaffected.", hw_b4: "Found an error? Please report it to <a href='mailto:kontakt@cyberlage.org'>kontakt@cyberlage.org</a>.", hw_c_h: "Links, trademarks and rights", hw_l3: "Linked third-party pages were checked when the link was set. Their operators are responsible for their content. If we learn of legal violations, we remove the link.", hw_c2: "Product and company names are trademarks of their respective owners. They are used for identification only and imply no cooperation.", hw_c3: "The seal in the footer is the <a href='https://dreierlabs.com/en/audit/#dl360-cyberlage.org'>Dreier 360 Seal</a>: automatic checks by Dreier Labs. It is not a certificate from a testing body.", hw_c4: "Code is under the MIT licence. Texts, rules and the Dreier Gauge are under CC BY 4.0, free to use with credit \u201cDreier Gauge (Dreier-Pegel) by Steve Dreier (Dreier Labs), cyberlage.org, CC BY 4.0\u201d. Names, logo and design are not released. Details in the <a href='/LICENSE'>licence</a>. The data analysed belongs to the sources named.", hw_h2: "## privacy", hw_ds: "In short: this site sets no cookies, does not measure usage behaviour and embeds no third-party content. There is no account and no form.", hw_d1_h: "Controller", hw_d1: "Steve Dreier (Dreier Labs), address in the <a href='impressum.html'>legal notice</a>, email <a href='mailto:kontakt@cyberlage.org'>kontakt@cyberlage.org</a>.", hw_d2_h: "Visiting the site (hosting)", hw_d2: "<p>The site is delivered via Cloudflare (Cloudflare, Inc., 101 Townsend St., San Francisco, CA 94107, USA). On every visit Cloudflare processes technically necessary connection data:</p><ul class='txt-liste'><li>IP address</li><li>date and time</li><li>requested address</li><li>amount of data transferred</li><li>browser and operating system</li><li>the previously visited page, if your browser sends it</li></ul><p>The purpose is to deliver the site and to fend off attacks. The legal basis is Art. 6(1)(f) GDPR: our legitimate interest in secure and stable operation.</p>", hw_d2b: "<p>Cloudflare acts on our behalf (Art. 28 GDPR, Data Processing Addendum). Data may be processed in the USA. According to Cloudflare it is certified under the EU-US Data Privacy Framework (adequacy decision, Art. 45 GDPR); the EU standard contractual clauses apply in addition.</p><p>How long Cloudflare keeps connection data is set out in <a href='https://www.cloudflare.com/privacypolicy/' target='_blank' rel='noopener'>Cloudflare's privacy policy</a>. We keep no log files of our own and build no user profiles.</p>", hw_d3_h: "Storage in your browser", hw_d3: "<p>Your browser's local storage holds only:</p><ul class='txt-liste'><li>your settings: language, skin, effects (alert, Matrix), average lines in the chart, dismissed notes</li><li>if you use them: your filter, your chosen area and your check marks in the patches section</li></ul><p>None of it is transmitted to us or to third parties. This is necessary so the site can remember your choices (Section 25(2) no. 2 TDDDG); no consent is required for it.</p><p>You can delete the data at any time by removing the site data for cyberlage.org in your browser.</p>", hw_d4_h: "Contact by email", hw_d4: "If you write to us, we process your details in order to answer the enquiry (Art. 6(1)(f) GDPR). We delete them once the enquiry is settled and no statutory retention duty prevents it.", hw_d5_h: "External links, Telegram and RSS", hw_d5: "<p>Links to sources, to GitHub and to the Telegram channel lead to other providers. Data flows there only when you click the link; the provider's own privacy rules then apply.</p><p>Fetching the RSS feed involves only the connection data described above.</p>", hw_d6_h: "Your rights", hw_d6: "<p>You have the right to:</p><ul class='txt-liste'><li>access (Art. 15 GDPR)</li><li>rectification (Art. 16)</li><li>erasure (Art. 17)</li><li>restriction of processing (Art. 18)</li><li>data portability (Art. 20)</li></ul><p>You may object to processing based on legitimate interests (Art. 21). An email to the address above is enough.</p>", hw_d6b: "<p>You may also lodge a complaint with a data protection supervisory authority (Art. 77 GDPR), for example the State Commissioner for Data Protection of Lower Saxony.</p><p>There is no automated decision-making or profiling. The connection data is technically required; without it the site cannot be retrieved.</p>", hw_zurueck: "Back to the start page", hw_imp: "Legal notice",
  };

  // Dynamische Texte (Funktionen oder Strings je Sprache)
  var S = {
    rechnung: { de: function (f, e, h, r, m, med) { return [
        "<p><strong>So entsteht der Dreier-Pegel:</strong> ein Score von 0 bis 100 aus zehn Bausteinen in vier Gruppen: Ausnutzung, Warnungen, Angriffsaktivität und externe Einschätzungen (<a href='#signale' data-offen='k-s-score'>alle Bausteine</a>).</p><p>Jeder Baustein wird an seiner Schwelle gemessen (bei acht das obere Viertel der eigenen Historie, bei BSI Cyber Index und SANS Infocon eine gesetzte Marke), dann wird je Gruppe und über die Gruppen gemittelt. 50 heißt: Die Regelschwellen sind im Schnitt erreicht, 100: im Schnitt doppelt so weit.</p><p><strong>Stufen</strong> (bestätigt am 10.12.2026):</p><ul><li>unter 35: ruhig</li><li>35 bis 49: unauffällig</li><li>50 bis 63: angespannt</li><li>64 bis 79: hoch</li><li>ab 80: außergewöhnlich</li></ul><p><strong>Baustein KEV-Menge:</strong> gezählt wird, wie viele Schwachstellen in den letzten " + f + " Tagen neu in den CISA-KEV-Katalog aufgenommen wurden, weltweit und über alle Hersteller.</p>",
        "<ul><li><strong>niedrig:</strong> weniger als " + e + " neue Einträge</li><li><strong>erhöht:</strong> " + e + " bis " + (h - 1) + "</li><li><strong>hoch:</strong> " + h + " oder mehr</li></ul>",
        "<p><strong>Aufschlag:</strong> Sind unter den neuen Einträgen mindestens " + r + " mit bekannter Ransomware-Nutzung, steigt die Stufe um eine Ebene.</p>",
        "<p><strong>Woher die Schwellen kommen:</strong> aus den letzten " + m + " Monaten des Katalogs (das Anlaufjahr 2022 zählt nicht mit). " + e + " ist das 75. Perzentil, " + h + " das 90. Perzentil der 30-Tage-Zählung (Median " + med + "). Erhöht heißt also: mehr Neuzugänge als in drei von vier üblichen Zeiträumen.</p>",
        "<p class='dim'>Nicht Teil des Pegels: die Prognose (EPSS) und die ENISA-Zahlen. Sie dienen nur zur Einordnung. Der Pegel misst Aktivität in Katalogen und Warndiensten, keine Zahl von Angriffen. <a href='/RULES.md'>Alle Regeln</a></p>"].join(""); },
      en: function (f, e, h, r, m, med) { return [
        "<p><strong>How the Dreier Gauge arises:</strong> a score from 0 to 100 from ten components in four groups: exploitation, warnings, attack activity and external assessments (<a href='#signale' data-offen='k-s-score'>all components</a>).</p><p>Each component is measured against its threshold (for eight the top quarter of their own history, for the BSI Cyber Index and SANS Infocon a fixed mark), then averaged per group and across groups. 50 means the rule thresholds are reached on average, 100 twice as far.</p><p><strong>Levels</strong> (confirmed on 10 Dec 2026):</p><ul><li>below 35: calm</li><li>35 to 49: unremarkable</li><li>50 to 63: tense</li><li>64 to 79: high</li><li>from 80: exceptional</li></ul><p><strong>Component KEV count:</strong> counted is how many vulnerabilities were newly added to the CISA KEV catalog in the last " + f + " days, worldwide and across all vendors.</p>",
        "<ul><li><strong>low:</strong> fewer than " + e + " new entries</li><li><strong>elevated:</strong> " + e + " to " + (h - 1) + "</li><li><strong>high:</strong> " + h + " or more</li></ul>",
        "<p><strong>Surcharge:</strong> if at least " + r + " of the new entries have known ransomware use, the level goes up by one step.</p>",
        "<p><strong>Where the thresholds come from:</strong> the last " + m + " months of the catalog (the 2022 start-up year is excluded). " + e + " is the 75th percentile and " + h + " the 90th percentile of the 30-day count (median " + med + "). Elevated therefore means more additions than in three out of four typical periods.</p>",
        "<p class='dim'>Not part of the gauge: the forecast (EPSS) and the ENISA figures. They are for context only. The gauge measures activity in catalogs and warning services, not a number of attacks. <a href='/RULES.md'>All rules</a></p>"].join(""); } },
    ab_info: { de: function (f, g, h, sw, a) { return "Die Prognose blickt auf neue Schwachstellen (CVE) der letzten " + f + " Tage, die noch nicht im KEV stehen: " + g + " geprüft, " + h + " davon mit mindestens " + sw + " % geschätzter Wahrscheinlichkeit, in den nächsten 30 Tagen ausgenutzt zu werden.\nDie Schätzung stammt von EPSS (FIRST), nicht von uns. Die zehn höchsten stehen hier. Stand: " + a + "."; },
               en: function (f, g, h, sw, a) { return "The forecast looks at new vulnerabilities (CVE) of the last " + f + " days that are not yet in the KEV: " + g + " checked, " + h + " of them with at least " + sw + " % estimated probability of being exploited in the next 30 days.\nThe estimate comes from EPSS (FIRST), not from us. The ten highest are listed here. As of: " + a + "."; } },
    ab_zeile: { de: function (p) { return p + " Wahrscheinlichkeit"; }, en: function (p) { return p + " probability"; } },
    keine: { de: "keine Daten", en: "no data" },
    niedrig: { de: "niedrig", en: "low" }, ruhig: { de: "ruhig", en: "calm" }, unauffaellig: { de: "unauffällig", en: "unremarkable" }, angespannt: { de: "angespannt", en: "tense" }, ausserordentlich: { de: "außergewöhnlich", en: "exceptional" }, erhoeht: { de: "erhöht", en: "elevated" }, hoch: { de: "hoch", en: "high" },
    erhoeht_lbl: { de: "erhöht", en: "elevated" },
    keine_bew: { de: "Keine Bewertung", en: "No rating" },
    laden_fehler: { de: "Die Daten konnten nicht geladen werden.", en: "The data could not be loaded." },
    kev_quelle: { de: function (v, a, l) { return "quelle: CISA KEV · veröffentlicht " + v + " · abgerufen " + a + " · lizenz " + l + " · geltungsbereich: weltweit"; },
                  en: function (v, a, l) { return "source: CISA KEV · published " + v + " · retrieved " + a + " · licence " + l + " · scope: worldwide"; } },
    sektor_txt: { de: function (j) { return "der erfassten Ereignisse " + j + " betrafen die öffentliche Verwaltung. Zur Einordnung, nicht Teil der Stufe."; },
                  en: function (j) { return "of the recorded events in " + j + " affected public administration. For context, not part of the level."; } },
    sektor_meta: { de: function (g, eu, q, seite, lz) { return "geltungsbereich: " + g + (eu ? ", nicht Deutschland" : "") + " · " + q + ", Seite " + seite + " · " + lz + " · "; },
                   en: function (g, eu, q, seite, lz) { return "scope: " + g + (eu ? ", not Germany" : "") + " · " + q + ", page " + seite + " · " + lz + " · "; } },
    quelle: { de: "Quelle", en: "Source" },
    verarbeitet: { de: function (lz, a) { return "verarbeitet · " + lz + (a ? " · abgerufen " + a : ""); },
                   en: function (lz, a) { return "processed · " + lz + (a ? " · retrieved " + a : ""); } },
    bekannt: { de: "bekannt", en: "known" }, nicht_bekannt: { de: "nicht bekannt", en: "not known" },
    treffer: { de: function (n, m) { return n + " von " + m + " Einträgen"; }, en: function (n, m) { return n + " of " + m + " entries"; } },
    alle: { de: function (n) { return "Alle " + n + " anzeigen"; }, en: function (n) { return "Show all " + n; } },
    luecke: { de: function (d) { return " Achtung: Wir sammeln erst seit dem " + d + ", die Zahlen decken noch nicht das ganze Fenster ab."; },
              en: function (d) { return " Note: we have only been collecting since " + d + ", so the figures do not yet cover the whole window."; } },
    bsi_info: { de: function (t, k, h, k7, h7, a) { return "Letzte " + t + " Tage: " + k + " kritisch, " + h + " hoch" + (k7 == null ? "" : " (davon 7 Tage: " + k7 + " kritisch, " + h7 + " hoch)") + ". Abgerufen " + a + "."; },
                en: function (t, k, h, k7, h7, a) { return "Last " + t + " days: " + k + " critical, " + h + " high" + (k7 == null ? "" : " (of which 7 days: " + k7 + " critical, " + h7 + " high)") + ". Retrieved " + a + "."; } },
    schwere: { de: { kritisch: "kritisch", hoch: "hoch" }, en: { kritisch: "critical", hoch: "high" } },
    eu_info: { de: function (n, t, a) { return n + " neu als ausgenutzt gemeldet in den letzten " + t + " Tagen. Abgerufen " + a + "."; },
               en: function (n, t, a) { return n + " newly reported as exploited in the last " + t + " days. Retrieved " + a + "."; } },
    v_titel: { de: function (a, b, mn, mx, z) { return "Neu aufgenommene Schwachstellen pro 30 Tage, " + a + " bis " + b + ": niedrigster Wert " + mn + ", höchster " + mx + ", zuletzt " + z + "."; },
               en: function (a, b, mn, mx, z) { return "Newly added vulnerabilities per 30 days, " + a + " to " + b + ": lowest " + mn + ", highest " + mx + ", latest " + z + "."; } },
    v_tip: { de: function (d, n, st) { return d + ": " + n + " neu in 30 Tagen" + (st ? ", Stufe " + st : ""); },
             en: function (d, n, st) { return d + ": " + n + " new in 30 days" + (st ? ", level " + st : ""); } },
    v_leg: { de: function (m) { return "Jeder Balken ist eine Woche der letzten " + m + " Monate: grün niedrig, gelb erhöht, rot hoch, gemessen an den heutigen Schwellen. Quelle: CISA KEV (CC0 1.0), eigene Auswertung."; },
             en: function (m) { return "Each bar is one week of the last " + m + " months: green low, yellow elevated, red high, measured against today’s thresholds. Source: CISA KEV (CC0 1.0), own analysis."; } }
  };

  var api = {
    lang: L,
    t: function (k) {
      var e = S[k]; if (!e) return k;
      var v = e[L]; var args = Array.prototype.slice.call(arguments, 1);
      return typeof v === "function" ? v.apply(null, args) : v;
    },
    locale: L === "de" ? "de-DE" : "en-GB",
    pick: function (de, en) { return L === "en" && en ? en : de; }
  };
  window.I18N = api;

  document.documentElement.lang = L;
  if (L === "en") {
    Array.prototype.forEach.call(document.querySelectorAll("[data-t]"), function (n) {
      var v = EN[n.getAttribute("data-t")]; if (v !== undefined) n.innerHTML = v;
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-t-ph]"), function (n) {
      var v = EN[n.getAttribute("data-t-ph")]; if (v !== undefined) n.setAttribute("placeholder", v);
    });
    if (/hinweise/.test(location.pathname)) document.title = "Notes and privacy – Cyberlage";  /* Titel und Beschreibung der Startseite stehen fertig im HTML von /en/ */
  }
  /* Englische Browser auf der deutschen Startseite: ein Hinweis mit einem Tipp nach /en/, keine automatische Weiterleitung
     (Suchmaschinen melden sich wie ein englischer Browser und sollen die deutsche Seite lesen). "Nicht mehr zeigen" wird gemerkt. */
  (function () {
    if (!START || EN_PFAD || (navigator.language || "de").slice(0, 2) === "de") return;
    try { if (localStorage.getItem("cl_en_zeile") === "aus") return; } catch (e) { }
    var z = document.createElement("div"), a = document.createElement("a"), x = document.createElement("button");
    z.className = "en-zeile mono"; z.lang = "en"; z.setAttribute("role", "region"); z.setAttribute("aria-label", "Language"); z.appendChild(document.createTextNode("This page is available in English. "));
    a.href = "/en/" + location.search + location.hash; a.textContent = "Switch to English"; a.hreflang = "en"; z.appendChild(a);
    x.type = "button"; x.textContent = "\u00d7"; x.setAttribute("aria-label", "Hide this note");
    x.addEventListener("click", function () { try { localStorage.setItem("cl_en_zeile", "aus"); } catch (e) { } z.parentNode.removeChild(z); });
    z.appendChild(x);
    var sk = document.querySelector("a.skip");  // der Sprunglink „Zum Inhalt“ bleibt das Erste auf der Seite
    document.body.insertBefore(z, sk ? sk.nextSibling : document.body.firstChild);
  })();
  var b = document.getElementById("sprache");
  if (b) {
    b.textContent = L === "de" ? "EN" : "DE";
    b.setAttribute("aria-label", L === "de" ? "EN: Switch to English" : "DE: Auf Deutsch wechseln");  // der vorgelesene Name beginnt mit dem sichtbaren Text (WCAG 2.5.3)
    b.lang = L === "de" ? "en" : "de";
    b.addEventListener("click", function () {
      try { localStorage.setItem("lang", L === "de" ? "en" : "de"); } catch (e) { }
      if (!START) { location.reload(); return; }
      // Zurück nach Deutsch mit ?lang=de, sonst leitet die Sprachwahl auf "/" manche Browser gleich wieder nach /en/.
      var q = new URLSearchParams(location.search); q.delete("lang"); if (L === "en") q.set("lang", "de");
      var s = q.toString();
      location.href = (L === "de" ? "/en/" : "/") + (s ? "?" + s : "") + location.hash;
    });
  }
})();
(function () {
  // Alle Links nach außen und auf Rohdateien öffnen in einem neuen Tab, die Seite selbst bleibt stehen
  document.addEventListener("click", function (e) {
    var l = e.target.closest && e.target.closest("a[href]"); if (!l) return;
    var h = l.getAttribute("href") || "";
    if ((/^https?:\/\//i.test(h) && l.hostname !== location.hostname) || /\.(json|xml|csv|ics)(\?|$)/i.test(h)) { l.target = "_blank"; l.rel = "noopener"; }
  }, true);
})();
