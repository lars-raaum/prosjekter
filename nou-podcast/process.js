// Lager én podkastepisode fra den nyeste NOU-en i inbox/.
//
// Flyt: inbox/<id>.docx (fra Mac-en) eller <id>.pdf (Kudos-reserven, se kudos.js) + <id>.json  →  Claude finner sammendragskapitlet  →  ElevenLabs
//       →  Podbean  →  e-post  →  state.json oppdateres og filene fjernes fra inbox/
//
//   node process.js             vanlig kjøring
//   node process.js --dry-run   ingen ElevenLabs/Podbean/e-post; skriver teksten til out/
//
// Sperrer mot dyre uhell (kan overstyres med miljøvariabler):
//   - maks én episode per kjøring, og bare den nyeste
//   - NOU-er eldre enn MAX_AGE_DAYS hoppes over
//   - MAX_CHARS_PER_EPISODE og MAX_CHARS_PER_MONTH (tegn til ElevenLabs)

const fs = require('fs');
const path = require('path');
const Anthropic = require('@anthropic-ai/sdk').default;
const { zodOutputFormat } = require('@anthropic-ai/sdk/helpers/zod');
const { z } = require('zod');
const { parseDocx, sectionWithChildren } = require('./lib/docx');
const { parsePdf } = require('./lib/pdf');
const { sendMail } = require('../felles/mailjet');

const DRY_RUN = process.argv.includes('--dry-run');
const DIR = __dirname;
const INBOX = path.join(DIR, 'inbox');
const OUT = path.join(DIR, 'out');
const STATE_FILE = path.join(DIR, 'state.json');

const MAX_AGE_DAYS = Number(process.env.MAX_AGE_DAYS || 7);
const MAX_CHARS_PER_EPISODE = Number(process.env.MAX_CHARS_PER_EPISODE || 80000);
const MAX_CHARS_PER_MONTH = Number(process.env.MAX_CHARS_PER_MONTH || 200000);
const ELEVEN_MODEL = process.env.ELEVENLABS_MODEL || 'eleven_flash_v2_5';
const USD_PER_1K_CHARS = ELEVEN_MODEL.includes('flash') || ELEVEN_MODEL.includes('turbo') ? 0.04 : 0.08;

const SPOKEN_DISCLAIMER =
  'Dette er en KI-stemme som leser sammendraget fra en norsk offentlig utredning. ' +
  'Opplesningen er laget med ElevenLabs som et hobbyprosjekt, og det kan forekomme feil. ' +
  'Hele utredningen finner du på regjeringen.no.';
const DESCRIPTION_DISCLAIMER =
  'En KI-stemme leser sammendragskapitlet fra Norges offentlige utredninger. Dette er et hobbyprosjekt ' +
  'som benytter ElevenLabs til å generere opplesning, det kan oppstå feil. NOU-ene og deres sammendrag ' +
  'kan leses på regjeringen.no.';

// ---------------------------------------------------------------------------
// Tilstand
// ---------------------------------------------------------------------------

// Avslutt med punktum så TTS tar en pause etter overskrifter og tittel
const sentence = s => (/[.!?:]$/.test(s.trim()) ? s.trim() : `${s.trim()}.`);

const loadState = () => JSON.parse(fs.readFileSync(STATE_FILE, 'utf8'));
const saveState = s => fs.writeFileSync(STATE_FILE, JSON.stringify(s, null, 2) + '\n');
const month = () => new Date().toISOString().slice(0, 7);

function record(state, id, entry) {
  state.processed[id] = { ...state.processed[id], ...entry, updatedAt: new Date().toISOString() };
}

function removeFromInbox(id) {
  for (const ext of ['.docx', '.pdf', '.json']) fs.rmSync(path.join(INBOX, id + ext), { force: true });
}

// ---------------------------------------------------------------------------
// Claude: finn sammendraget og lag episodebeskrivelse
// ---------------------------------------------------------------------------

const client = new Anthropic();
const MODEL = 'claude-opus-5-5';

const Selection = z.object({
  indices: z.array(z.number().int()).describe('Indeksene til overskriftene som utgjør sammendraget, i rekkefølge'),
  heading: z.string().describe('Navnet på sammendragskapitlet slik det står i dokumentet'),
  confident: z.boolean().describe('false hvis du er usikker på at dette er riktig kapittel'),
  reason: z.string().describe('Kort begrunnelse, én setning'),
});

async function findSummary(meta, sections) {
  const toc = sections.map(s =>
    `[${s.index}] ${'  '.repeat(Math.max(0, s.level - 1))}${s.heading} — ${s.chars} tegn — «${s.body.slice(0, 160).replace(/\s+/g, ' ')}»`
  ).join('\n');

  const response = await client.messages.parse({
    model: MODEL,
    max_tokens: 4000,
    output_config: { effort: 'low', format: zodOutputFormat(Selection) },
    system:
      'Du hjelper med å lage en podkast som leser opp sammendraget av norske offentlige utredninger (NOU). ' +
      'Du får innholdsfortegnelsen til en NOU og skal peke ut kapitlet som er utvalgets sammendrag av hele utredningen. ' +
      'Det kan hete «Sammendrag», «Hovedbudskap», «Utvalgets oppsummering», «Utvalgets vurderinger og anbefalinger i korte trekk» eller lignende, ' +
      'og ligger som regel tidlig, ofte i kapittel 1 eller 2. Ta ikke med mandat, sammensetning, lesehenvisning, ' +
      'engelsk sammendrag (summary in English) eller forsideinformasjon. ' +
      'Har sammendraget underkapitler, velger du hovedoverskriften – underkapitlene tas med automatisk. ' +
      'Finnes det både «Hovedbudskap» og et lengre «Sammendrag», velg «Sammendrag» med mindre det er over 70 000 tegn. ' +
      'Indeks 0 med nivå 0 er tekst før første overskrift; velg den bare hvis sammendraget åpenbart står der.',
    messages: [{
      role: 'user',
      content: `NOU: ${meta.title}\n\nInnholdsfortegnelse (indeks, overskrift, antall tegn, starten av teksten):\n${toc}`,
    }],
  });

  if (response.stop_reason === 'refusal') throw new Error('Claude avslo forespørselen');
  const sel = response.parsed_output;
  if (!sel || sel.indices.length === 0) throw new Error('Claude fant ikke noe sammendrag');

  // Hovedoverskrift + underkapitler, uten duplikater
  const picked = new Map();
  for (const i of sel.indices) {
    if (!sections[i]) continue;
    for (const s of sectionWithChildren(sections, i)) picked.set(s.index, s);
  }
  const parts = [...picked.values()].sort((a, b) => a.index - b.index);
  const text = parts
    .map((s, n) => (n === 0 ? s.body : `${sentence(s.heading)}\n\n${s.body}`).trim())
    .filter(Boolean)
    .join('\n\n');

  return { ...sel, text, headings: parts.map(s => s.heading) };
}

async function describe(meta, text) {
  const response = await client.messages.create({
    model: MODEL,
    max_tokens: 4000,
    output_config: { effort: 'low' },
    system: 'Du skriver episodebeskrivelser for en podkast som leser opp sammendrag av NOU-er. Skriv nøkternt og presist på bokmål, uten overskrifter eller markdown.',
    messages: [{
      role: 'user',
      content: `Skriv en beskrivelse på 120–200 ord av denne NOU-en basert på sammendraget under. Få fram hva utvalget har sett på og de viktigste forslagene.\n\nNOU: ${meta.title}\n\n${text}`,
    }],
  });
  if (response.stop_reason === 'refusal') return meta.description || '';
  return response.content.filter(b => b.type === 'text').map(b => b.text).join('').trim();
}

// ---------------------------------------------------------------------------
// ElevenLabs
// ---------------------------------------------------------------------------

function chunkText(text, max = 4500) {
  const paras = text.split(/\n+/);
  const chunks = [];
  let cur = '';
  const push = () => { if (cur.trim()) chunks.push(cur.trim()); cur = ''; };
  for (const p of paras) {
    if ((cur + '\n' + p).length <= max) { cur += (cur ? '\n' : '') + p; continue; }
    push();
    if (p.length <= max) { cur = p; continue; }
    // Svært lange avsnitt deles på setninger
    for (const s of p.split(/(?<=[.!?])\s+/)) {
      if ((cur + ' ' + s).length > max) push();
      cur += (cur ? ' ' : '') + s;
    }
  }
  push();
  return chunks;
}

async function textToSpeech(text) {
  const { ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID } = process.env;
  if (!ELEVENLABS_API_KEY || !ELEVENLABS_VOICE_ID) throw new Error('Mangler ELEVENLABS_API_KEY eller ELEVENLABS_VOICE_ID');

  const chunks = chunkText(text);
  const buffers = [];
  for (let i = 0; i < chunks.length; i++) {
    console.log(`🔊 ElevenLabs ${i + 1}/${chunks.length} (${chunks[i].length} tegn)`);
    let lastErr;
    for (let attempt = 1; attempt <= 3; attempt++) {
      const res = await fetch(
        `https://api.elevenlabs.io/v1/text-to-speech/${ELEVENLABS_VOICE_ID}?output_format=mp3_44100_64`,
        {
          method: 'POST',
          headers: { 'xi-api-key': ELEVENLABS_API_KEY, 'Content-Type': 'application/json', Accept: 'audio/mpeg' },
          body: JSON.stringify({
            text: chunks[i],
            model_id: ELEVEN_MODEL,
            language_code: 'no',
            previous_text: chunks[i - 1]?.slice(-500),
            next_text: chunks[i + 1]?.slice(0, 500),
            voice_settings: { stability: 0.7, similarity_boost: 0.3 },
          }),
        }
      );
      if (res.ok) { buffers.push(Buffer.from(await res.arrayBuffer())); lastErr = null; break; }
      lastErr = new Error(`ElevenLabs ${res.status}: ${(await res.text()).slice(0, 300)}`);
      if (res.status < 500 && res.status !== 429) break; // ingen vits å prøve igjen på 4xx
      await new Promise(r => setTimeout(r, 5000 * attempt));
    }
    if (lastErr) throw lastErr;
  }
  return Buffer.concat(buffers);
}

// ---------------------------------------------------------------------------
// Podbean
// ---------------------------------------------------------------------------

async function publishToPodbean({ title, description, audio }) {
  const { PODBEAN_CLIENT_ID, PODBEAN_CLIENT_SECRET } = process.env;
  if (!PODBEAN_CLIENT_ID || !PODBEAN_CLIENT_SECRET) throw new Error('Mangler PODBEAN_CLIENT_ID eller PODBEAN_CLIENT_SECRET');

  const tokenRes = await fetch('https://api.podbean.com/v1/oauth/token', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
      Authorization: 'Basic ' + Buffer.from(`${PODBEAN_CLIENT_ID}:${PODBEAN_CLIENT_SECRET}`).toString('base64'),
    },
    body: new URLSearchParams({ grant_type: 'client_credentials' }),
  });
  const token = (await tokenRes.json()).access_token;
  if (!token) throw new Error(`Podbean-innlogging feilet (${tokenRes.status})`);

  const filename = `${title.replace(/[^\wæøåÆØÅ -]/g, '').replace(/\s+/g, '-').slice(0, 80)}.mp3`;
  const authRes = await fetch('https://api.podbean.com/v1/files/uploadAuthorize?' + new URLSearchParams({
    access_token: token, filename, filesize: String(audio.length), content_type: 'audio/mpeg',
  }));
  const { presigned_url, file_key } = await authRes.json();
  if (!presigned_url) throw new Error(`Podbean uploadAuthorize feilet (${authRes.status})`);

  const put = await fetch(presigned_url, { method: 'PUT', headers: { 'Content-Type': 'audio/mpeg' }, body: audio });
  if (!put.ok) throw new Error(`Opplasting til Podbean feilet (${put.status})`);

  const epRes = await fetch('https://api.podbean.com/v1/episodes', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      access_token: token, title, content: description, status: 'publish', type: 'public', media_key: file_key,
    }),
  });
  const ep = await epRes.json();
  if (!epRes.ok || !ep.episode) throw new Error(`Podbean-episode feilet (${epRes.status}): ${JSON.stringify(ep).slice(0, 300)}`);
  return ep.episode.permalink_url || ep.episode.player_url || '';
}

// ---------------------------------------------------------------------------
// Hovedflyt
// ---------------------------------------------------------------------------

async function main() {
  const state = loadState();
  state.processed ||= {};
  state.monthlyChars ||= {};

  const inbox = fs.existsSync(INBOX)
    ? fs.readdirSync(INBOX).filter(f => f.endsWith('.json')).map(f => {
        const meta = JSON.parse(fs.readFileSync(path.join(INBOX, f), 'utf8'));
        return { ...meta, id: meta.id || f.replace(/\.json$/, '') };
      })
    : [];

  // Ferdigbehandlede som likevel ligger i inbox fjernes
  for (const m of inbox.filter(m => state.processed[m.id])) removeFromInbox(m.id);

  // Mac-en fant NOU-en, men fikk ikke lastet ned Word-filen
  for (const m of inbox.filter(m => !state.processed[m.id] && m.error)) {
    console.log(`⚠️  ${m.title}: ${m.error}`);
    if (DRY_RUN) continue;
    record(state, m.id, { status: 'fetch-failed', title: m.title, error: m.error });
    removeFromInbox(m.id);
    saveState(state);
    await sendMail({
      subject: `NOU-podkast: fikk ikke hentet ${m.title}`,
      text: `${m.error}\n${m.link}\n\nReserven prøver å hente PDF-en fra Kudos i de neste daglige kjøringene. ` +
        `Vil du heller bruke Word-filen: last den ned selv og legg den i nou-podcast/inbox/ som ${m.id}.docx, ` +
        `sammen med ${m.id}.json (kopier fra git-historikken), og slett oppføringen i state.json.`,
      fromName: 'NOU-podkast',
    });
  }

  const pending = inbox
    .filter(m => !state.processed[m.id] && ['.docx', '.pdf'].some(ext => fs.existsSync(path.join(INBOX, m.id + ext))))
    .sort((a, b) => new Date(b.pubDate) - new Date(a.pubDate));

  if (pending.length === 0) { console.log('Ingen nye NOU-er i inbox.'); return; }

  const meta = pending[0];
  console.log(`📄 ${meta.title} (publisert ${meta.pubDate})`);
  if (pending.length > 1) console.log(`   ${pending.length - 1} til venter – tas i neste kjøring.`);

  const ageDays = (Date.now() - new Date(meta.pubDate)) / 864e5;
  if (ageDays > MAX_AGE_DAYS && !process.env.FORCE) {
    console.log(`⏭️  Eldre enn ${MAX_AGE_DAYS} dager – hoppes over.`);
    if (!DRY_RUN) {
      record(state, meta.id, { status: 'skipped-too-old', title: meta.title });
      removeFromInbox(meta.id);
      saveState(state);
      await sendMail({ subject: `NOU-podkast: hoppet over ${meta.title}`, text: `${meta.title} er ${Math.round(ageDays)} dager gammel og ble ikke lest inn.\n${meta.link}\n\nKjør workflowen med FORCE=1 hvis du vil ha den likevel.`, fromName: 'NOU-podkast' });
    }
    return;
  }

  // 1. Les Word-filen (eller PDF-en fra Kudos) og finn sammendraget
  const docx = path.join(INBOX, meta.id + '.docx');
  const source = fs.existsSync(docx) ? 'word' : 'pdf';
  const { sections, warnings } = source === 'word' ? await parseDocx(docx) : await parsePdf(path.join(INBOX, meta.id + '.pdf'));
  console.log(`📑 ${sections.length} seksjoner fra ${source === 'word' ? 'Word' : 'PDF (Kudos)'}`);
  if (source === 'pdf') for (const w of warnings) console.log(`   ⚠️  ${w}`);
  const summary = await findSummary(meta, sections);
  console.log(`🧭 Valgt: ${summary.headings.join(' / ')} – ${summary.text.length} tegn${summary.confident ? '' : ' (USIKKER)'}\n   ${summary.reason}`);

  const title = meta.title.replace(/\s+-\s+/, ' – ');
  const spoken = `${sentence(title)}\n\n${SPOKEN_DISCLAIMER}\n\n${sentence(summary.heading)}\n\n${summary.text}`;
  const cost = (spoken.length / 1000) * USD_PER_1K_CHARS;
  const usedThisMonth = state.monthlyChars[month()] || 0;
  console.log(`💰 ${spoken.length} tegn ≈ $${cost.toFixed(2)} (${ELEVEN_MODEL}); brukt denne måneden: ${usedThisMonth} av ${MAX_CHARS_PER_MONTH}`);

  if (DRY_RUN) {
    fs.mkdirSync(OUT, { recursive: true });
    fs.writeFileSync(path.join(OUT, `${meta.id}.txt`), spoken);
    console.log(`🧪 Dry run: tekst skrevet til out/${meta.id}.txt`);
    return;
  }

  // 2. Sperrer
  const stop = async (status, why) => {
    console.log(`⛔ ${why}`);
    record(state, meta.id, { status, title: meta.title, chars: spoken.length, heading: summary.heading, source });
    removeFromInbox(meta.id);
    saveState(state);
    await sendMail({
      subject: `NOU-podkast: ${meta.title} ble ikke lest inn`,
      text: `${why}\n\nValgt kapittel: ${summary.headings.join(' / ')}\nBegrunnelse: ${summary.reason}\n${meta.link}\n\nVil du ha den likevel: kjør workflowen for hånd med FORCE=1 og høyere tak.`,
      fromName: 'NOU-podkast',
    });
  };
  if (!summary.confident && !process.env.FORCE) return stop('needs-review', 'Claude var usikker på hvilket kapittel som er sammendraget.');
  if (spoken.length > MAX_CHARS_PER_EPISODE && !process.env.FORCE) return stop('too-long', `Sammendraget er ${spoken.length} tegn (tak: ${MAX_CHARS_PER_EPISODE}), ca. $${cost.toFixed(2)}.`);
  if (usedThisMonth + spoken.length > MAX_CHARS_PER_MONTH && !process.env.FORCE) return stop('over-budget', `Månedstaket på ${MAX_CHARS_PER_MONTH} tegn ville blitt passert.`);

  // 3. Lyd – registreres før Podbean, så en Podbean-feil ikke fører til ny (betalt) opplesning
  const description = await describe(meta, summary.text);
  const audio = await textToSpeech(spoken);
  state.monthlyChars[month()] = usedThisMonth + spoken.length;
  fs.mkdirSync(OUT, { recursive: true });
  fs.writeFileSync(path.join(OUT, `${meta.id}.mp3`), audio);
  record(state, meta.id, { status: 'audio-generated', title: meta.title, chars: spoken.length, heading: summary.heading, source });
  saveState(state);

  // 4. Publiser
  const html = `<p>${DESCRIPTION_DISCLAIMER}</p><p>${description.replace(/\n+/g, '</p><p>')}</p><p><a href="${meta.link}">${title} på regjeringen.no</a></p>`;
  let url;
  try {
    url = await publishToPodbean({ title, description: html, audio });
  } catch (err) {
    record(state, meta.id, { status: 'publish-failed', error: err.message });
    removeFromInbox(meta.id);
    saveState(state);
    await sendMail({
      subject: `NOU-podkast: publisering feilet for ${meta.title}`,
      text: `Lyden er laget (lastes ned som artifact fra GitHub Actions-kjøringen), men Podbean feilet:\n${err.message}\n\nBeskrivelse:\n${description}`,
      fromName: 'NOU-podkast',
    });
    throw err;
  }

  record(state, meta.id, { status: 'published', episodeUrl: url });
  removeFromInbox(meta.id);
  saveState(state);
  console.log(`✅ Publisert: ${url}`);
  await sendMail({
    subject: `🎙️ Ny episode: ${title}`,
    text: `${url}\n\nKapittel: ${summary.headings.join(' / ')} (${spoken.length} tegn, ca. $${cost.toFixed(2)})` +
      (source === 'pdf' ? '\nKilde: PDF fra Kudos (Word-filen kom ikke fra Mac-en) – lytt gjerne gjennom for feil fra PDF-lesingen.' : '') +
      `\n\n${description}`,
    fromName: 'NOU-podkast',
  });
}

main().catch(err => {
  console.error('❌', err);
  process.exit(1);
});
