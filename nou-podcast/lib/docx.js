// Leser en NOU i Word-format (.docx) og deler den i seksjoner etter overskriftsstilene
// regjeringen.no bruker. Basert på den gamle podcast-generator-koden.

const mammoth = require('mammoth');

// NOU-spesifikke Word-stiler → HTML-overskrifter
const STYLE_MAP = [
  "p[style-name='del-nr']      => h1.del-nr:fresh",
  "p[style-name='del-tittel']  => h1.del-tittel:fresh",
  "p[style-name='Overskrift1'] => h2:fresh",
  "p[style-name='Overskrift2'] => h3:fresh",
  "p[style-name='Overskrift3'] => h4:fresh",
  "p[style-name='Overskrift4'] => h5:fresh",
  "p[style-name='Heading 1']   => h2:fresh",
  "p[style-name='Heading 2']   => h3:fresh",
  "p[style-name='Heading 3']   => h4:fresh",
];

function stripHtml(html) {
  return html
    .replace(/<\/(p|li|h[1-6]|tr)>/g, '\n')
    .replace(/<[^>]+>/g, ' ')
    .replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .replace(/&nbsp;/g, ' ').replace(/&quot;/g, '"').replace(/&#39;/g, "'")
    .replace(/[ \t]+/g, ' ')
    .replace(/ *\n */g, '\n')
    .replace(/\n{3,}/g, '\n\n')
    .trim();
}

/**
 * @returns {{ sections: Array<{index, level, heading, body, chars}>, warnings: string[] }}
 * Seksjon med level 0 er teksten før første overskrift (forsiden og ev. et innledende sammendrag).
 */
async function parseDocx(filePath) {
  const result = await mammoth.convertToHtml(
    { path: filePath },
    // Bilder (figurer) kastes – de kan utgjøre 90 % av HTML-en
    { styleMap: STYLE_MAP, convertImage: mammoth.images.imgElement(() => ({ src: '' })) }
  );
  const html = result.value
    // Fotnotehenvisninger og tabeller leses ikke opp
    .replace(/<sup>[\s\S]*?<\/sup>/g, '')
    .replace(/<table[\s\S]*?<\/table>/g, '\n')
    // Fotnotelisten mammoth legger til slutt
    .replace(/<ol>\s*<li id="footnote-[\s\S]*$/, '');

  const parts = html.split(/(<h[1-5][^>]*>[\s\S]*?<\/h[1-5]>)/g);
  const sections = [];

  const pre = stripHtml(parts[0] || '');
  if (pre) sections.push({ index: 0, level: 0, heading: '(tekst før første overskrift)', body: pre, chars: pre.length });

  for (let i = 1; i < parts.length; i += 2) {
    const level = parseInt(parts[i].match(/^<h([1-5])/)[1], 10);
    const heading = stripHtml(parts[i]).replace(/\s+/g, ' ');
    const body = stripHtml(parts[i + 1] || '');
    if (!heading) continue;
    sections.push({ index: sections.length, level, heading, body, chars: body.length });
  }

  const warnings = result.messages.filter(m => m.type === 'warning').map(m => m.message);
  return { sections, warnings };
}

/**
 * Teksten i en seksjon pluss alle underseksjoner (til neste overskrift på samme eller høyere nivå).
 */
function sectionWithChildren(sections, index) {
  const start = sections[index];
  const out = [start];
  for (let i = index + 1; i < sections.length; i++) {
    if (start.level > 0 && sections[i].level <= start.level) break;
    if (start.level === 0) break;
    out.push(sections[i]);
  }
  return out;
}

module.exports = { parseDocx, sectionWithChildren };
