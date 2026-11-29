// Sjekker ledige hytter hos Lågøya eller DNT og sender e-post når noe er ledig.
//
//   node check.js lagoya                      alle datoer i config.json
//   node check.js lagoya --cancellation-window bare datoer som starter om 10–12 dager
//   node check.js dnt                         faste datoer + de neste helgene
//   legg til --dry-run for å ikke sende e-post
//
// Resultatet lagres i <site>/results/check_YYYY-MM-DD.json (leses av weather-bot).

const fs = require('fs');
const path = require('path');
const puppeteer = require('puppeteer');
const { sendMail } = require('../felles/mailjet');

const site = process.argv[2];
const cancellationWindow = process.argv.includes('--cancellation-window');
const config = JSON.parse(fs.readFileSync(path.join(__dirname, 'config.json'), 'utf8'));
const TZ = 'Europe/Oslo';

if (!['lagoya', 'dnt'].includes(site)) {
  console.error('Bruk: node check.js <lagoya|dnt> [--cancellation-window] [--dry-run]');
  process.exit(2);
}

// ---------------------------------------------------------------------------
// Datoer
// ---------------------------------------------------------------------------

const osloDate = (d = new Date()) => d.toLocaleDateString('sv-SE', { timeZone: TZ }); // YYYY-MM-DD
const addDays = (ymd, n) => {
  const d = new Date(`${ymd}T12:00:00Z`);
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
};

function upcomingWeekends(count) {
  const today = osloDate();
  const dow = new Date(`${today}T12:00:00Z`).getUTCDay(); // 0 = søndag
  let untilFriday = 5 - dow;
  if (untilFriday <= 0) untilFriday += 7;
  const ranges = [];
  for (let w = 0; w < count; w++) {
    const fri = addDays(today, untilFriday + 7 * w);
    const sat = addDays(fri, 1);
    const sun = addDays(fri, 2);
    ranges.push({ startDate: fri, endDate: sat, description: `Helg ${w + 1}, fre–lør` });
    ranges.push({ startDate: sat, endDate: sun, description: `Helg ${w + 1}, lør–søn` });
  }
  return ranges;
}

function dateRangesToCheck() {
  const today = osloDate();
  let ranges = [...config[site].dateRanges];
  if (site === 'dnt') ranges.push(...upcomingWeekends(config.dnt.upcomingWeekends || 0));
  ranges = ranges.filter(r => r.endDate > today);
  if (cancellationWindow) {
    const from = addDays(today, 10), to = addDays(today, 12);
    console.log(`Avbestillingsvindu: start mellom ${from} og ${to}`);
    ranges = ranges.filter(r => r.startDate >= from && r.startDate <= to);
  }
  // fjern duplikater
  const seen = new Set();
  return ranges.filter(r => !seen.has(r.startDate + r.endDate) && seen.add(r.startDate + r.endDate));
}

// ---------------------------------------------------------------------------
// Sidelesing (logikken er uendret fra de gamle sjekkerne)
// ---------------------------------------------------------------------------

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function checkLagoya(page, cabin, startDate, endDate) {
  const url = `https://www.lagoya.no/hytte/${cabin}?startDate=${startDate}&endDate=${endDate}`;
  await page.goto(url, { waitUntil: 'networkidle0', timeout: 90000 });
  await sleep(10000);
  const data = await page.evaluate(() => {
    const buttons = Array.from(document.querySelectorAll('button'));
    const text = document.body.innerText;
    // Ny side (2026): aktiv "Legg i handlekurv" = ledig; deaktivert + "Hytta er blokkert" = opptatt/stengt
    const cartEnabled = buttons.some(b => b.innerText.trim() === 'Legg i handlekurv' && !b.disabled);
    // Gammel side: "Reserver" eller "Totalpris … NOK"
    const legacy = buttons.some(b => b.innerText.includes('Reserver')) ||
      buttons.some(b => b.innerText.includes('Totalpris') && b.innerText.includes('NOK'));
    const blocked = text.includes('Hytta er blokkert') || text.includes('Ikke tilgjengelig på valgt dato');
    const recognized = buttons.some(b => b.innerText.trim() === 'Legg i handlekurv') || legacy || blocked;
    return { isAvailable: (cartEnabled || legacy) && !blocked, recognized };
  });
  // Kjenner vi ikke igjen siden, regnes det som feil (gir rød kjøring hvis alt feiler)
  if (!data.recognized) throw new Error('Kjente ikke igjen siden – har Lågøya endret nettsiden?');
  return { cabin, startDate, endDate, url, isAvailable: data.isAvailable };
}

async function checkDnt(page, cabin, startDate, endDate) {
  const url = `https://hyttebestilling.dnt.no/hytte/${cabin.id}?startDate=${startDate}&endDate=${endDate}`;
  await page.goto(url, { waitUntil: 'networkidle0', timeout: 90000 });

  // Godta cookie-banner hvis den finnes
  await page.evaluate(() => {
    const words = ['godta', 'aksepter', 'tillat', 'ok', 'godkjenn', 'jeg forstår', 'forstår', 'accept', 'allow'];
    const buttons = Array.from(document.querySelectorAll('button, a.button, .button, [role="button"]'));
    for (const w of words) {
      const b = buttons.find(btn => (btn.innerText || '').toLowerCase().includes(w));
      if (b) { b.click(); return; }
    }
  }).catch(() => {});
  await sleep(2000);
  await sleep(10000);

  const data = await page.evaluate(() => {
    const pattern = /(\d+)\/(\d+)\s+ledig/i;
    const matches = [];
    document.querySelectorAll('*').forEach(el => {
      const m = (el.innerText || '').match(pattern);
      if (m) matches.push({ available: parseInt(m[1]), total: parseInt(m[2]) });
    });
    const cartButtons = Array.from(document.querySelectorAll('button'))
      .filter(b => b.innerText.trim() === 'Legg i handlekurv');
    return {
      isAvailable: matches.some(m => m.available > 0) || cartButtons.some(b => !b.disabled),
      availableCount: matches[0]?.available || 0,
      totalCount: matches[0]?.total || 0
    };
  });
  return { cabin: cabin.name, cabinId: cabin.id, startDate, endDate, url, ...data };
}

// ---------------------------------------------------------------------------
// Kjøring
// ---------------------------------------------------------------------------

function saveResults(results) {
  const dir = path.join(__dirname, site, 'results');
  fs.mkdirSync(dir, { recursive: true });
  const file = path.join(dir, `check_${osloDate()}.json`);
  let existing = { checks: [] };
  if (fs.existsSync(file)) {
    try { existing = JSON.parse(fs.readFileSync(file, 'utf8')); } catch {}
  }
  existing.checks = existing.checks || [];
  existing.checks.push({
    checkTime: new Date().toISOString(),
    mode: cancellationWindow ? 'cancellation-window' : 'all',
    totalChecked: results.length,
    availableCount: results.filter(r => r.isAvailable).length,
    errorCount: results.filter(r => r.error).length,
    results
  });
  fs.writeFileSync(file, JSON.stringify(existing, null, 2) + '\n');
  console.log(`✅ Lagret ${file}`);
}

async function main() {
  const ranges = dateRangesToCheck();
  const cabins = config[site].cabins;
  console.log(`${site}: ${cabins.length} hytter × ${ranges.length} datoperioder`);
  ranges.forEach(r => console.log(`  ${r.startDate} → ${r.endDate}${r.description ? ' (' + r.description + ')' : ''}`));

  const results = [];
  if (ranges.length > 0) {
    const browser = await puppeteer.launch({ headless: true, args: ['--no-sandbox', '--disable-setuid-sandbox'] });
    try {
      for (const cabin of cabins) {
        for (const { startDate, endDate } of ranges) {
          const name = cabin.name || cabin;
          const page = await browser.newPage();
          try {
            const r = site === 'lagoya'
              ? await checkLagoya(page, cabin, startDate, endDate)
              : await checkDnt(page, cabin, startDate, endDate);
            console.log(`${r.isAvailable ? '🟢' : '⚪'} ${name} ${startDate}–${endDate}`);
            results.push(r);
          } catch (err) {
            console.error(`❌ ${name} ${startDate}–${endDate}: ${err.message}`);
            results.push({ cabin: name, startDate, endDate, isAvailable: false, error: err.message });
          } finally {
            await page.close().catch(() => {});
          }
        }
      }
    } finally {
      await browser.close();
    }
  }

  saveResults(results);

  const available = results.filter(r => r.isAvailable);
  const label = site === 'lagoya' ? 'Lågøya' : 'DNT';
  if (available.length > 0) {
    const text = available.map(r =>
      `🏠 ${r.cabin}: ${r.startDate} → ${r.endDate}${r.availableCount ? ` (${r.availableCount}/${r.totalCount} ledige)` : ''}\nBestill: ${r.url}`
    ).join('\n\n') + `\n\n---\nSjekket ${results.length} kombinasjoner, ${available.length} ledige.`;
    await sendMail({ subject: `🏠 Ledig hytte: ${label} (${available.length})`, text, fromName: 'Hyttesjekk' });
  } else {
    console.log('Ingen ledige – ingen e-post sendt.');
  }

  // Rød kjøring i GitHub hvis alt feilet (siden har trolig endret seg)
  if (results.length > 0 && results.every(r => r.error)) {
    console.error('Alle sjekker feilet.');
    process.exit(1);
  }
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
