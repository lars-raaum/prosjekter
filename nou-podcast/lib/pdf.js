// Leser en NOU i PDF-format (reserve når Word-filen ikke er tilgjengelig) og deler den
// i seksjoner etter PDF-ens bokmerker. Gir samme form som parseDocx, så resten av
// flyten (Claude velger sammendraget fra innholdsfortegnelsen) er lik.
//
// Opprydding:
//  - topptekst/bunntekst: linjer som går igjen på mange sider, og rene sidetall
//  - fotnoter og fotnotehenvisninger: tekst med mindre skrift enn brødteksten
//  - orddeling ved linjeskift slås sammen

const MIN_FONT_RATIO = 0.88; // tekst mindre enn dette × brødtekst regnes som fotnote/henvisning

const norm = s => s.toLowerCase().replace(/\d+/g, '#').replace(/\s+/g, ' ').trim();
const squash = s => s.toLowerCase().replace(/[^a-zæøå0-9]/g, '');

async function readPages(doc) {
  const pages = [];
  for (let p = 1; p <= doc.numPages; p++) {
    const page = await doc.getPage(p);
    const { items } = await page.getTextContent();
    const mid = page.getViewport({ scale: 1 }).width / 2;
    page.cleanup();
    // Rotert tekst (vannmerker som «Foreløpig utgave», tekst i figurer) tas ikke med
    const list = items.filter(i => i.str && i.str.trim() && Math.abs(i.transform[1]) < 0.01 && Math.abs(i.transform[2]) < 0.01).map(i => ({
      str: i.str, x: i.transform[4], y: i.transform[5], w: i.width, size: Math.hypot(i.transform[2], i.transform[3]),
    }));
    // Første tekst i høyre halvdel per linje – brukes til å finne høyre spaltes venstremarg
    const rows = new Map();
    for (const i of list) {
      const y = Math.round(i.y);
      // Enkelttegn (f.eks. bindestrek ved orddeling, som kan ligge rett før midten) teller ikke
      const right = i.x >= mid - 20 && i.str.trim().length > 1 ? i.x : Infinity;
      rows.set(y, Math.min(rows.get(y) ?? Infinity, right));
    }
    pages.push({ list, rowStarts: [...rows.values()] });
  }

  // To spalter: høyre spaltes venstremarg er den samme gjennom hele dokumentet, så den finnes
  // én gang. En side regnes som tospaltet når flere linjer starter der og nesten ingen tekst
  // krysser margen (helbredde avsnitt, bokser og figurer gjør det).
  const tally = new Map();
  for (const { rowStarts } of pages) for (const x of rowStarts) if (x !== Infinity) tally.set(Math.round(x), (tally.get(Math.round(x)) || 0) + 1);
  const totalRows = pages.reduce((n, p) => n + p.rowStarts.length, 0);
  const [splitX, hits] = [...tally].sort((a, b) => b[1] - a[1])[0] || [0, 0];
  const docTwoCols = hits >= totalRows * 0.15;

  return pages.map(({ list, rowStarts }) => {
    const startsAtSplit = rowStarts.filter(x => Math.abs(x - splitX) <= 2).length;
    const crossing = list.filter(i => i.x < splitX - 3 && i.x + i.w > splitX + 3).length;
    // Topp-/bunntekst krysser ofte margen, så noen få kryssende elementer tåles
    const twoCols = docTwoCols && startsAtSplit >= 3 && crossing <= Math.max(3, rowStarts.length * 0.1);
    for (const i of list) i.col = twoCols && i.x >= splitX - 3 ? 1 : 0;
    return list;
  });
}

// Vanligste skriftstørrelse (vektet med tekstmengde) = brødtekst
function bodyFontSize(pages) {
  const weight = new Map();
  for (const items of pages) for (const i of items) {
    const k = Math.round(i.size * 2) / 2;
    weight.set(k, (weight.get(k) || 0) + i.str.length);
  }
  return [...weight.entries()].sort((a, b) => b[1] - a[1])[0]?.[0] || 10;
}

// Tabellrader (leses ikke opp, som i Word-versjonen): minst tre tall som utgjør ≥ 40 % av ordene
function isTableRow(text) {
  const tokens = text.split(/\s+/);
  const nums = tokens.filter(t => /^[-–+]?\d[\d.,]*%?$/.test(t)).length;
  return nums >= 3 && nums / tokens.length >= 0.4;
}

// Elementer → linjer (samme y), med avstand til forrige linje for avsnittsskift
function toLines(items, minSize) {
  const rows = new Map();
  for (const i of items) {
    if (i.size < minSize) continue;
    const key = `${i.col}:${Math.round(i.y)}`;
    const alt = [`${i.col}:${Math.round(i.y) - 1}`, `${i.col}:${Math.round(i.y) + 1}`].find(k => rows.has(k));
    const row = rows.get(key) || rows.get(alt);
    if (row) row.push(i); else rows.set(key, [i]);
  }
  const join = r => {
    let t = '';
    let end = null;
    for (const i of r) {
      // Mellomrom når det er et synlig gap mellom to tekstbiter
      if (end !== null && i.x - end > i.size * 0.15 && !/\s$/.test(t) && !/^\s/.test(i.str)) t += ' ';
      t += i.str;
      end = i.x + i.w;
    }
    return t.replace(/\s+/g, ' ').trim();
  };
  return [...rows.values()]
    .map(r => r.sort((a, b) => a.x - b.x))
    .map(r => ({ col: r[0].col, y: r[0].y, size: Math.max(...r.map(i => i.size)), text: join(r) }))
    .filter(l => l.text && !isTableRow(l.text))
    // Venstre spalte ovenfra og ned, så høyre
    .sort((a, b) => a.col - b.col || b.y - a.y);
}

function joinLines(lines, bodySize) {
  let out = '';
  let prev = null;
  for (const l of lines) {
    if (prev) {
      const gap = l.col !== prev.col ? 0 : prev.y - l.y;
      const newPara = gap > bodySize * 1.9 || l.size > bodySize * 1.15 || prev.size > bodySize * 1.15;
      if (!newPara && /-$/.test(out) && /^[a-zæøå]/.test(l.text)) {
        if (/^(og|eller|samt|til)\b/.test(l.text)) out += ' ' + l.text;           // «areal- og naturhensyn»
        else if (/[A-ZÆØÅ0-9]-$/.test(out)) out += l.text;                     // «SMR-design»
        else out = out.slice(0, -1) + l.text;                                   // orddeling
      } else out += (newPara ? '\n' : ' ') + l.text;
    } else out += l.text;
    prev = l;
  }
  // Senket skrift (CO₂) forsvinner med fotnotefilteret
  return out.replace(/\bCO(?= ?-| )/g, 'CO2').replace(/CO2 -/g, 'CO2-');
}

async function outlineEntries(doc) {
  const out = [];
  async function walk(items, level) {
    for (const it of items || []) {
      let page = null;
      try {
        const dest = typeof it.dest === 'string' ? await doc.getDestination(it.dest) : it.dest;
        if (dest) page = (await doc.getPageIndex(dest[0])) + 1;
      } catch { /* bokmerke uten gyldig mål */ }
      // «2.1 Bakteppe» → «Bakteppe» (som i Word-filen); «Kapittel 2 …» og «Del II …» beholdes
      const raw = it.title.replace(/\s+/g, ' ').trim();
      if (page) out.push({ heading: raw.replace(/^\d+(\.\d+)*\s+(?=\D)/, ''), raw, level, page });
      await walk(it.items, level + 1);
    }
  }
  await walk(await doc.getOutline(), 1);
  return out;
}

// Overskrifter = korte linjer med større skrift enn brødteksten. Nivå etter størrelse (størst = 1).
function fontHeadings(pageLines, bodySize) {
  // Tekst som går igjen på mange sider (vannmerke som «Foreløpig utgave», løpende titler) er ikke overskrifter
  const perPage = new Map();
  const key = l => l.text.toLowerCase().replace(/\s+/g, ' ');
  for (const lines of pageLines) for (const k of new Set(lines.map(key))) perPage.set(k, (perPage.get(k) || 0) + 1);
  const frequent = l => (perPage.get(key(l)) || 0) >= Math.max(3, pageLines.length * 0.05);

  const found = [];
  pageLines.forEach((lines, p) => lines.forEach((l, i) => {
    if (l.size < bodySize * 1.15 || l.text.length > 150 || !/[a-zæøå]{2}/i.test(l.text)) return;
    if (frequent(l) || /\.{4,}/.test(l.text)) return; // vannmerke, innholdsfortegnelse
    const prev = found[found.length - 1];
    // Overskrift over flere linjer slås sammen
    if (prev && prev.page === p + 1 && prev.lastLine === i - 1 && Math.abs(prev.size - l.size) < 0.5) {
      prev.raw += ' ' + l.text; prev.lastLine = i; return;
    }
    found.push({ raw: l.text, size: l.size, page: p + 1, line: i, lastLine: i });
  }));
  // Nivå: fra nummereringen («1» = 1, «1.1» = 2, …) når den finnes; ellers fra skriftstørrelsen,
  // sammenlignet med størrelsen på nummererte overskrifter (eller rangert etter størrelse)
  const numLevel = h => { const m = h.raw.match(/^(\d+(?:\.\d+)*)\s+\S/); return m ? m[1].split('.').length : null; };
  const bySize = new Map();
  for (const h of found) { const n = numLevel(h); if (n && !bySize.has(Math.round(h.size))) bySize.set(Math.round(h.size), n); }
  const ranked = [...new Set(found.map(h => Math.round(h.size)))].sort((a, b) => b - a);
  const sizeLevel = size => {
    if (bySize.size === 0) return Math.min(4, ranked.indexOf(size) + 1);
    const known = [...bySize].sort((a, b) => Math.abs(a[0] - size) - Math.abs(b[0] - size))[0];
    return size > Math.max(...bySize.keys()) ? 1 : known[1];
  };
  return found.map(h => ({
    raw: h.raw,
    heading: h.raw.replace(/^\d+(\.\d+)*\s+(?=\D)/, ''),
    level: Math.min(4, numLevel(h) || sizeLevel(Math.round(h.size))),
    page: h.page,
    line: h.line,
  }));
}

/**
 * @returns {{ sections: Array<{index, level, heading, body, chars}>, warnings: string[] }}
 */
async function parsePdf(filePath) {
  const { getDocument } = await import('pdfjs-dist/legacy/build/pdf.mjs');
  const fs = require('fs');
  const doc = await getDocument({ data: new Uint8Array(fs.readFileSync(filePath)), verbosity: 0 }).promise;
  const warnings = [];

  const pages = await readPages(doc);
  const bodySize = bodyFontSize(pages);
  let pageLines = pages.map(items => toLines(items, bodySize * MIN_FONT_RATIO));

  // Topptekst/bunntekst: første/siste to linjer som (med tall maskert) går igjen på ≥ 15 % av sidene
  // «Kant» = blant de to øverste eller to nederste linjene på siden, uansett spalte
  const isEdge = (lines, l) => {
    const ys = [...new Set(lines.map(x => Math.round(x.y)))].sort((a, b) => b - a);
    const y = Math.round(l.y);
    return ys.indexOf(y) < 2 || ys.indexOf(y) >= ys.length - 2;
  };
  const counts = new Map();
  for (const lines of pageLines) {
    const edge = new Set(lines.filter(l => isEdge(lines, l)).map(l => norm(l.text)));
    for (const k of edge) counts.set(k, (counts.get(k) || 0) + 1);
  }
  const limit = Math.max(3, pages.length * 0.15);
  const repeated = new Set([...counts].filter(([, n]) => n >= limit).map(([k]) => k));
  // Løpende titler fjernes overalt (på sider med helsidesfigurer havner de midt på), sidetall bare i kanten
  pageLines = pageLines.map(lines => lines.filter(l =>
    !repeated.has(norm(l.text)) && !(isEdge(lines, l) && /^\d{1,4}$/.test(l.text))
    && !/^(\d{1,4} )?NOU \d{4}: ?\d+( \d{1,4})?$/.test(l.text)));

  // Bokmerkene gir sikrest inndeling. Mangler de eller er de ubrukelige (f.eks. ett «Tom side»),
  // finnes overskriftene ut fra skriftstørrelsen i stedet.
  let positions;
  const entries = await outlineEntries(doc);
  if (entries.length >= 5) {
    // Finn linjen der hver overskrift starter på sin side (ellers sidens start)
    positions = entries.map(e => {
      const lines = pageLines[e.page - 1] || [];
      const target = squash(e.raw);
      // Linjen starter med overskriften, eller overskriften starter med linjen (overskrift over flere linjer)
      const idx = lines.findIndex(l => {
        const t = squash(l.text);
        return t.length > 3 && (t.startsWith(target.slice(0, 20)) || target.startsWith(t));
      });
      return { ...e, line: Math.max(0, idx) };
    });
  } else {
    warnings.push(`PDF-en har ${entries.length} bokmerker – overskrifter funnet fra skriftstørrelse`);
    positions = fontHeadings(pageLines, bodySize);
  }
  if (positions.length === 0) {
    const body = pageLines.map(l => joinLines(l, bodySize)).join('\n');
    return { sections: [{ index: 0, level: 0, heading: '(hele dokumentet)', body, chars: body.length }], warnings };
  }

  // Tekst mellom to posisjoner (side, linje)
  const slice = (from, to) => {
    const lines = [];
    for (let p = from.page; p <= (to ? to.page : pageLines.length); p++) {
      const all = pageLines[p - 1] || [];
      const start = p === from.page ? from.line : 0;
      const end = to && p === to.page ? to.line : all.length;
      lines.push(...all.slice(start, end));
    }
    return lines;
  };

  const sections = [];
  const pre = joinLines(slice({ page: 1, line: 0 }, positions[0]), bodySize).trim();
  if (pre) sections.push({ index: 0, level: 0, heading: '(tekst før første overskrift)', body: pre, chars: pre.length });

  for (let i = 0; i < positions.length; i++) {
    const lines = slice(positions[i], positions[i + 1]);
    // Dropp selve overskriftslinjen(e) – overskriften legges til separat
    const headSquash = squash(positions[i].raw);
    while (lines.length && headSquash.includes(squash(lines[0].text)) && squash(lines[0].text).length > 0) lines.shift();
    const body = joinLines(lines, bodySize).trim();
    sections.push({ index: sections.length, level: positions[i].level, heading: positions[i].heading, body, chars: body.length });
  }

  await doc.destroy();
  return { sections, warnings };
}

module.exports = { parsePdf };
