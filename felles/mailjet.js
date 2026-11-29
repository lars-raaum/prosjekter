// Felles e-postsending via Mailjet for alle prosjekter i repoet.
// Leser MAILJET_API_KEY, MAILJET_API_SECRET, EMAIL_FROM og EMAIL_TO fra miljøet.
// Med DRY_RUN=1 eller --dry-run skrives e-posten til konsollen i stedet.

const DRY_RUN = process.env.DRY_RUN === '1' || process.argv.includes('--dry-run');

async function sendMail({ subject, text, html, fromName = 'Prosjekter' }) {
  if (DRY_RUN) {
    console.log(`\n🧪 DRY RUN – e-post ikke sendt\nEmne: ${subject}\n${'-'.repeat(50)}\n${text}\n${'-'.repeat(50)}`);
    return;
  }

  const { MAILJET_API_KEY, MAILJET_API_SECRET, EMAIL_FROM, EMAIL_TO } = process.env;
  if (!MAILJET_API_KEY || !MAILJET_API_SECRET || !EMAIL_FROM || !EMAIL_TO) {
    throw new Error('Mangler MAILJET_API_KEY, MAILJET_API_SECRET, EMAIL_FROM eller EMAIL_TO');
  }

  const auth = Buffer.from(`${MAILJET_API_KEY}:${MAILJET_API_SECRET}`).toString('base64');
  const res = await fetch('https://api.mailjet.com/v3.1/send', {
    method: 'POST',
    headers: { Authorization: `Basic ${auth}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      Messages: [{
        From: { Email: EMAIL_FROM, Name: fromName },
        To: [{ Email: EMAIL_TO }],
        Subject: subject,
        TextPart: text,
        ...(html ? { HTMLPart: html } : {})
      }]
    })
  });

  const body = await res.json().catch(() => ({}));
  if (!res.ok || body.Messages?.[0]?.Status !== 'success') {
    throw new Error(`Mailjet feilet (${res.status}): ${JSON.stringify(body).slice(0, 300)}`);
  }
  console.log(`📧 E-post sendt: ${subject}`);
}

module.exports = { sendMail, DRY_RUN };
