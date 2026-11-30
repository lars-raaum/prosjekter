// Reserve når Mac-en ikke har levert Word-filen: henter PDF-en fra Kudos (DFØ), som ikke
// ligger bak Cloudflare og derfor kan nås fra GitHub Actions.
//
// Kjøres før process.js. For hver NOU i RSS-feeden som er
//   - eldre enn GRACE_HOURS (Mac-en har hatt sjansen sin) og yngre enn MAX_AGE_DAYS,
//   - ikke ligger i inbox/, og
//   - ikke er behandlet (eller bare har status fetch-failed fra Mac-en),
// legges <id>.pdf og <id>.json i inbox/. process.js tar det derfra.
//
//   node kudos.js

const fs = require('fs');
const path = require('path');

const FEED = 'https://www.regjeringen.no/no/rss/Rss/2581966/?documentType=dokumenter/nouer';
const KUDOS = 'https://kudos.dfo.no/api/v0/documents?type=NOU';
const GRACE_HOURS = Number(process.env.GRACE_HOURS || 30);
const MAX_AGE_DAYS = Number(process.env.MAX_AGE_DAYS || 7);

const DIR = __dirname;
const INBOX = path.join(DIR, 'inbox');
const STATE = JSON.parse(fs.readFileSync(path.join(DIR, 'state.json'), 'utf8'));

// Kudos lukker av og til forbindelsen – prøv opptil tre ganger
async function get(url, opts) {
  for (let attempt = 1; ; attempt++) {
    try {
      const res = await fetch(url, opts);
      if (!res.ok) throw new Error(`${url} ${res.status}`);
      return res;
    } catch (err) {
      if (attempt >= 3) throw err;
      await new Promise(r => setTimeout(r, 3000 * attempt));
    }
  }
}

const decode = s => s.replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").trim();
const idFrom = s => (s.match(/nou-(\d{4})-(\d+)/i) || s.match(/NOU (\d{4}): ?(\d+)/))?.slice(1, 3).join('-');

async function feed() {
  const xml = await (await get(FEED, { headers: { 'User-Agent': 'Mozilla/5.0 (nou-podcast)' } })).text();
  return [...xml.matchAll(/<item>([\s\S]*?)<\/item>/g)].map(([, raw]) => {
    const get = tag => decode((raw.match(new RegExp(`<${tag}>([\\s\\S]*?)</${tag}>`)) || [])[1] || '');
    const link = get('link').split('?')[0];
    const n = idFrom(link);
    return n && { id: `nou-${n}`, title: get('title'), link, pubDate: new Date(get('pubDate')).toISOString(), description: get('description') };
  }).filter(Boolean);
}

async function main() {
  const now = Date.now();
  const due = (await feed()).filter(item => {
    const hours = (now - new Date(item.pubDate)) / 36e5;
    const status = STATE.processed?.[item.id]?.status;
    // Feilet Mac-en, er det ingen grunn til å vente
    return (hours >= GRACE_HOURS || status === 'fetch-failed') && hours <= MAX_AGE_DAYS * 24
      && (!status || status === 'fetch-failed')
      && !fs.existsSync(path.join(INBOX, item.id + '.json'));
  });
  if (due.length === 0) { console.log('Kudos-reserve: ingenting å hente.'); return; }

  const kudos = (await get(KUDOS).then(r => r.json())).data || [];
  for (const item of due) {
    const doc = kudos.find(d => `nou-${idFrom(d.external_public_url || '') || idFrom(d.title)}` === item.id);
    const file = doc && (doc.files.find(f => f.is_primary && f.mimetype === 'application/pdf') || doc.files.find(f => f.mimetype === 'application/pdf'));
    if (!file) { console.log(`Kudos-reserve: ${item.id} finnes ikke i Kudos ennå.`); continue; }

    const data = Buffer.from(await get(file.url).then(r => r.arrayBuffer()));
    if (data.subarray(0, 4).toString() !== '%PDF') { console.log(`Kudos-reserve: ${item.id} ga ikke en PDF.`); continue; }

    fs.mkdirSync(INBOX, { recursive: true });
    fs.writeFileSync(path.join(INBOX, item.id + '.pdf'), data);
    fs.writeFileSync(path.join(INBOX, item.id + '.json'), JSON.stringify({ ...item, pdfUrl: file.url, source: 'kudos' }, null, 2) + '\n');
    // Mac-feilen er ikke lenger aktuell – nytt forsøk med PDF
    if (STATE.processed?.[item.id]?.status === 'fetch-failed') {
      delete STATE.processed[item.id];
      fs.writeFileSync(path.join(DIR, 'state.json'), JSON.stringify(STATE, null, 2) + '\n');
    }
    console.log(`Kudos-reserve: hentet ${item.title} (${Math.round(data.length / 1024)} kB PDF)`);
  }
}

main().catch(err => {
  // Reserven skal aldri stoppe vanlig behandling
  console.error('Kudos-reserve feilet:', err.message);
});
