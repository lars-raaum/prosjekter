// Weather Bot v1.0
// Daily weather check with smart recommendations
require('dotenv').config();

const axios = require('axios');
const fs = require('fs');
const path = require('path');
const winston = require('winston');
const moment = require('moment-timezone');

// Andre prosjekter i samme repo legger data her (tom inntil de er flyttet)
const REPO_ROOT = path.join(__dirname, '..');
const DRY_RUN = process.argv.includes('--dry-run');

// ============================================================================
// CONFIGURATION
// ============================================================================

const config = {
  weather: {
    apiUrl: 'https://api.met.no/weatherapi/locationforecast/2.0/compact',
    latitude: parseFloat(process.env.LATITUDE) || 59.91, // Oslo
    longitude: parseFloat(process.env.LONGITUDE) || 10.75,
    locationName: process.env.LOCATION_NAME || 'Oslo',
    // met.no krever kontaktinfo i User-Agent; settes som secret MET_CONTACT
    userAgent: `weather-bot/1.0 ${process.env.MET_CONTACT || ''}`.trim(),
    timeout: 10000
  },

  email: {
    from: process.env.EMAIL_FROM,
    fromName: process.env.EMAIL_FROM_NAME || 'Weather Bot',
    to: process.env.EMAIL_TO,
    mailjet: {
      apiKey: process.env.MAILJET_API_KEY,
      apiSecret: process.env.MAILJET_API_SECRET
    }
  },

  schedule: {
    time: process.env.SCHEDULE || '0 7 * * *', // 7 AM daily
    timezone: process.env.TIMEZONE || 'Europe/Oslo'
  }
};

// ============================================================================
// LOGGER SETUP
// ============================================================================

const logger = winston.createLogger({
  level: 'info',
  format: winston.format.combine(
    winston.format.timestamp({ format: 'YYYY-MM-DD HH:mm:ss' }),
    winston.format.printf(({ timestamp, level, message }) => {
      return `${timestamp} [${level.toUpperCase()}]: ${message}`;
    })
  ),
  transports: [
    new winston.transports.Console({
      format: winston.format.colorize({ all: true })
    })
  ]
});

// ============================================================================
// MAILJET SETUP
// ============================================================================

let mailjetAuth = null;
if (config.email.mailjet.apiKey && config.email.mailjet.apiSecret) {
  mailjetAuth = Buffer.from(
    `${config.email.mailjet.apiKey}:${config.email.mailjet.apiSecret}`
  ).toString('base64');
  logger.info('Mailjet authentication configured');
} else {
  logger.warn('Mailjet credentials not found');
}

// ============================================================================
// DIGEST DATA GATHERING FUNCTIONS
// ============================================================================

function getAudioSummaries() {
  const summariesDir = path.join(REPO_ROOT, 'audio-monitor', 'summaries');
  const cutoffTime = Date.now() - 24 * 60 * 60 * 1000;

  try {
    if (!fs.existsSync(summariesDir)) {
      return [];
    }

    const files = fs.readdirSync(summariesDir)
      .filter(f => f.endsWith('_summary.json'));

    const summaries = [];

    for (const file of files) {
      const filePath = path.join(summariesDir, file);
      const stats = fs.statSync(filePath);

      // Check if file was created in last 24 hours
      if (stats.mtimeMs >= cutoffTime) {
        try {
          const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));
          summaries.push(data);
        } catch (e) {
          logger.warn(`Failed to parse ${file}: ${e.message}`);
        }
      }
    }

    // Sort by timestamp (newest first)
    return summaries.sort((a, b) => {
      const timeA = moment(a.timestamp, 'DD.MM.YYYY HH:mm');
      const timeB = moment(b.timestamp, 'DD.MM.YYYY HH:mm');
      return timeB - timeA;
    });
  } catch (error) {
    logger.error(`Failed to read audio summaries: ${error.message}`);
    return [];
  }
}

function getNOUReleases() {
  try {
    const trackingFile = path.join(REPO_ROOT, 'nou-monitor', 'data', 'tracking.json');

    if (!fs.existsSync(trackingFile)) {
      return [];
    }

    const tracking = JSON.parse(fs.readFileSync(trackingFile, 'utf8'));
    const cutoffTime = new Date(Date.now() - 24 * 60 * 60 * 1000).toISOString();

    return tracking.processedNOUs
      .filter(entry => {
        if (typeof entry === 'string') return false; // Old format
        return entry.processedAt && entry.processedAt >= cutoffTime;
      })
      .sort((a, b) => b.processedAt.localeCompare(a.processedAt));
  } catch (error) {
    logger.error(`Failed to read NOU releases: ${error.message}`);
    return [];
  }
}

function getCabinAvailability() {
  const results = { lagoya: null, dnt: null };
  const dateStr = moment().tz(config.schedule.timezone).format('YYYY-MM-DD');

  // Lagoya
  try {
    const lagoyaFile = path.join(REPO_ROOT, 'cabin-checkers', 'lagoya', 'results', `check_${dateStr}.json`);

    if (fs.existsSync(lagoyaFile)) {
      const data = JSON.parse(fs.readFileSync(lagoyaFile, 'utf8'));
      results.lagoya = data.checks && data.checks.length > 0 ?
        data.checks[data.checks.length - 1] : null;
    }
  } catch (error) {
    logger.warn(`Failed to read Lagoya results: ${error.message}`);
  }

  // DNT
  try {
    const dntFile = path.join(REPO_ROOT, 'cabin-checkers', 'dnt', 'results', `check_${dateStr}.json`);

    if (fs.existsSync(dntFile)) {
      const data = JSON.parse(fs.readFileSync(dntFile, 'utf8'));
      results.dnt = data.checks && data.checks.length > 0 ?
        data.checks[data.checks.length - 1] : null;
    }
  } catch (error) {
    logger.warn(`Failed to read DNT results: ${error.message}`);
  }

  return results;
}

// ============================================================================
// WEATHER BOT CLASS
// ============================================================================

class WeatherBot {
  async fetchWeather() {
    try {
      const url = `${config.weather.apiUrl}?lat=${config.weather.latitude}&lon=${config.weather.longitude}`;

      logger.info(`Fetching weather for ${config.weather.locationName} (${config.weather.latitude}, ${config.weather.longitude})`);

      const response = await axios.get(url, {
        headers: {
          'User-Agent': config.weather.userAgent
        },
        timeout: config.weather.timeout
      });

      return response.data;
    } catch (error) {
      logger.error(`Weather fetch failed: ${error.message}`);
      throw error;
    }
  }

  analyzeWeather(weatherData) {
    try {
      const timeseries = weatherData.properties.timeseries;
      const now = moment().tz(config.schedule.timezone);

      // Get next 24 hours of weather
      const next24h = timeseries.filter(entry => {
        const entryTime = moment(entry.time);
        return entryTime.isAfter(now) && entryTime.isBefore(now.clone().add(24, 'hours'));
      });

      // Analyze weather patterns
      let totalPrecipitation = 0;
      let maxTemp = -999;
      let minTemp = 999;
      let maxWind = 0;
      let rainHours = 0;

      next24h.forEach(entry => {
        const instant = entry.data.instant.details;
        const next1h = entry.data.next_1_hours;

        // Temperature
        if (instant.air_temperature > maxTemp) maxTemp = instant.air_temperature;
        if (instant.air_temperature < minTemp) minTemp = instant.air_temperature;

        // Wind
        if (instant.wind_speed > maxWind) maxWind = instant.wind_speed;

        // Precipitation
        if (next1h && next1h.details.precipitation_amount) {
          totalPrecipitation += next1h.details.precipitation_amount;
          if (next1h.details.precipitation_amount > 0.1) {
            rainHours++;
          }
        }
      });

      return {
        maxTemp: Math.round(maxTemp),
        minTemp: Math.round(minTemp),
        maxWind: Math.round(maxWind),
        totalPrecipitation: Math.round(totalPrecipitation * 10) / 10,
        rainHours,
        summary: next24h[0]?.data?.next_6_hours?.summary?.symbol_code || 'unknown'
      };
    } catch (error) {
      logger.error(`Weather analysis failed: ${error.message}`);
      throw error;
    }
  }

  generateRecommendations(weather) {
    const recommendations = [];
    const emoji = [];

    // Rain check
    if (weather.totalPrecipitation > 5 || weather.rainHours > 4) {
      recommendations.push('☔ Husk paraply - mye regn i vente');
      emoji.push('☔');
    } else if (weather.totalPrecipitation > 1) {
      recommendations.push('🌂 Ta med paraply for sikkerhets skyld');
      emoji.push('🌂');
    } else {
      recommendations.push('☀️ Pent vær - ingen paraply nødvendig');
      emoji.push('☀️');
    }

    // Temperature check
    if (weather.maxTemp > 20) {
      recommendations.push('🌡️ Varmt - kle deg lett');
      emoji.push('🌡️');
    } else if (weather.maxTemp < 5) {
      recommendations.push('🧥 Kaldt - ta på deg ekstra lag');
      emoji.push('🧥');
    } else if (weather.maxTemp < 15) {
      recommendations.push('🧣 Litt kjølig - jakke anbefales');
      emoji.push('🧣');
    }

    // Wind check
    if (weather.maxWind > 15) {
      recommendations.push('💨 Mye vind - fest hatten!');
      emoji.push('💨');
    } else if (weather.maxWind > 10) {
      recommendations.push('🌬️ Blåsende - jakke med glidelås');
      emoji.push('🌬️');
    }

    // Bike weather
    if (weather.totalPrecipitation < 1 && weather.maxWind < 10 && weather.minTemp > 0) {
      recommendations.push('🚴 Perfekt sykkelvær!');
      emoji.push('🚴');
    } else if (weather.totalPrecipitation > 5 || weather.maxWind > 15) {
      recommendations.push('🚗 Ikke ideelt for sykkel - vurder bil/buss');
    }

    return {
      recommendations,
      primaryEmoji: emoji[0] || '🌤️'
    };
  }

  createEmailHTML(weather, recommendations) {
    const date = moment().tz(config.schedule.timezone).format('dddd, D. MMMM YYYY');

    return `
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Dagens værvarsling</title>
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f7fa;">
  <div style="max-width: 600px; margin: 20px auto; background: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">

    <!-- Header -->
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px 20px; text-align: center; color: white;">
      <div style="font-size: 48px; margin-bottom: 10px;">${recommendations.primaryEmoji}</div>
      <h1 style="margin: 0; font-size: 24px; font-weight: 600;">Værvarsling for ${config.weather.locationName}</h1>
      <p style="margin: 10px 0 0 0; opacity: 0.9; font-size: 14px;">${date}</p>
    </div>

    <!-- Weather Stats -->
    <div style="padding: 30px 20px;">
      <div style="display: table; width: 100%; margin-bottom: 25px;">
        <div style="display: table-row;">
          <div style="display: table-cell; padding: 15px; background: #f8f9fa; border-radius: 8px; text-align: center; width: 33%;">
            <div style="font-size: 32px; font-weight: 600; color: #2d3748;">${weather.maxTemp}°</div>
            <div style="font-size: 12px; color: #718096; margin-top: 5px;">Max</div>
          </div>
          <div style="display: table-cell; width: 10px;"></div>
          <div style="display: table-cell; padding: 15px; background: #f8f9fa; border-radius: 8px; text-align: center; width: 33%;">
            <div style="font-size: 32px; font-weight: 600; color: #2d3748;">${weather.minTemp}°</div>
            <div style="font-size: 12px; color: #718096; margin-top: 5px;">Min</div>
          </div>
          <div style="display: table-cell; width: 10px;"></div>
          <div style="display: table-cell; padding: 15px; background: #f8f9fa; border-radius: 8px; text-align: center; width: 33%;">
            <div style="font-size: 32px; font-weight: 600; color: #2d3748;">${weather.totalPrecipitation}</div>
            <div style="font-size: 12px; color: #718096; margin-top: 5px;">mm regn</div>
          </div>
        </div>
      </div>

      <!-- Recommendations -->
      <div style="background: #f0f4ff; border-left: 4px solid #667eea; border-radius: 8px; padding: 20px; margin-bottom: 20px;">
        <h2 style="margin: 0 0 15px 0; font-size: 18px; color: #2d3748;">📋 Anbefalinger</h2>
        ${recommendations.recommendations.map(rec =>
          `<div style="padding: 8px 0; color: #4a5568; font-size: 15px;">${rec}</div>`
        ).join('')}
      </div>

      <!-- Wind Info -->
      ${weather.maxWind > 5 ? `
      <div style="background: #f8f9fa; border-radius: 8px; padding: 15px; text-align: center;">
        <span style="font-size: 20px;">🌬️</span>
        <span style="color: #4a5568; margin-left: 10px;">Vind opptil ${weather.maxWind} m/s</span>
      </div>
      ` : ''}
    </div>

    <!-- Footer -->
    <div style="background: #f8f9fa; padding: 20px; text-align: center; border-top: 1px solid #e2e8f0;">
      <p style="color: #718096; font-size: 13px; margin: 0;">
        Værdata fra <a href="https://www.yr.no" style="color: #667eea; text-decoration: none;">Yr.no</a> (MET Norway / NRK)
      </p>
      <p style="color: #a0aec0; font-size: 12px; margin: 10px 0 0 0;">
        Weather Bot • Sendt via Mailjet
      </p>
    </div>
  </div>
</body>
</html>`;
  }

  createEmailText(weather, recommendations) {
    const date = moment().tz(config.schedule.timezone).format('dddd, D. MMMM YYYY');

    return `
${recommendations.primaryEmoji} VÆRVARSLING FOR ${config.weather.locationName.toUpperCase()}
${date}

TEMPERATUR
Max: ${weather.maxTemp}°C
Min: ${weather.minTemp}°C

NEDBØR
${weather.totalPrecipitation} mm regn

VIND
Opptil ${weather.maxWind} m/s

ANBEFALINGER
${recommendations.recommendations.map(rec => `• ${rec}`).join('\n')}

---
Værdata fra Yr.no (MET Norway / NRK)
Weather Bot
`.trim();
  }

  async sendEmail(weather, recommendations) {
    if (!mailjetAuth) {
      throw new Error('Mailjet not configured');
    }

    try {
      const subject = `${recommendations.primaryEmoji} Værvarsling ${config.weather.locationName} - ${weather.maxTemp}°C`;
      const htmlPart = this.createEmailHTML(weather, recommendations);
      const textPart = this.createEmailText(weather, recommendations);

      const emailData = {
        Messages: [{
          From: {
            Email: config.email.from,
            Name: config.email.fromName
          },
          To: [{ Email: config.email.to }],
          Subject: subject,
          HTMLPart: htmlPart,
          TextPart: textPart
        }]
      };

      const response = await axios.post('https://api.mailjet.com/v3.1/send', emailData, {
        headers: {
          'Authorization': `Basic ${mailjetAuth}`,
          'Content-Type': 'application/json'
        },
        timeout: 30000
      });

      if (response.data.Messages && response.data.Messages[0].Status === 'success') {
        const messageId = response.data.Messages[0].To[0].MessageID;
        logger.info(`✅ Email sent successfully! Message ID: ${messageId}`);
        return true;
      } else {
        logger.error(`Email sending failed: ${JSON.stringify(response.data)}`);
        return false;
      }
    } catch (error) {
      logger.error(`Email error: ${error.message}`);
      throw error;
    }
  }

  async checkAndNotify() {
    const checkTime = moment().tz(config.schedule.timezone).format('YYYY-MM-DD HH:mm:ss');
    logger.info(`\n${'='.repeat(60)}`);
    logger.info(`🌤️ Weather check started at ${checkTime}`);
    logger.info(`${'='.repeat(60)}`);

    try {
      // Fetch weather
      const weatherData = await this.fetchWeather();
      logger.info('Weather data fetched successfully');

      // Analyze
      const weather = this.analyzeWeather(weatherData);
      logger.info(`Analysis: ${weather.minTemp}°C - ${weather.maxTemp}°C, ${weather.totalPrecipitation}mm rain, ${weather.maxWind}m/s wind`);

      // Generate recommendations
      const recommendations = this.generateRecommendations(weather);
      logger.info(`Recommendations: ${recommendations.recommendations.length} items`);

      // Send email
      await this.sendEmail(weather, recommendations);

      logger.info(`${'='.repeat(60)}`);
      logger.info(`✅ Weather check completed successfully`);
      logger.info(`${'='.repeat(60)}\n`);

    } catch (error) {
      logger.error(`❌ Weather check failed: ${error.message}`);
      logger.error(`${'='.repeat(60)}\n`);
    }
  }

  // Morning Digest Methods
  async sendMorningDigest() {
    const checkTime = moment().tz(config.schedule.timezone).format('YYYY-MM-DD HH:mm:ss');
    logger.info(`\n${'='.repeat(60)}`);
    logger.info(`☀️ Morning digest generation started at ${checkTime}`);
    logger.info(`${'='.repeat(60)}`);

    try {
      // Fetch weather
      const weatherData = await this.fetchWeather();
      const weather = this.analyzeWeather(weatherData);
      const recommendations = this.generateRecommendations(weather);
      logger.info('Weather data processed');

      // Gather digest data
      const audioSummaries = getAudioSummaries();
      const nouReleases = getNOUReleases();
      const cabinAvailability = getCabinAvailability();

      logger.info(`Digest data: ${audioSummaries.length} audio, ${nouReleases.length} NOUs, cabin: ${cabinAvailability.lagoya ? 'Lagoya✓' : 'Lagoya✗'} ${cabinAvailability.dnt ? 'DNT✓' : 'DNT✗'}`);

      // Send digest email
      await this.sendDigestEmail(weather, recommendations, audioSummaries, nouReleases, cabinAvailability);

      logger.info(`${'='.repeat(60)}`);
      logger.info(`✅ Morning digest sent successfully`);
      logger.info(`${'='.repeat(60)}\n`);

    } catch (error) {
      logger.error(`❌ Morning digest failed: ${error.message}`);
      logger.error(`${'='.repeat(60)}\n`);
      throw error;
    }
  }

  async sendDigestEmail(weather, recommendations, audioSummaries, nouReleases, cabinAvailability) {
    const subject0 = `☀️ God morgen! Værvarsling + oppdateringer ${moment().tz(config.schedule.timezone).format('D. MMM')}`;
    if (DRY_RUN) {
      const out = path.join(__dirname, 'dry-run.html');
      fs.writeFileSync(out, this.createDigestEmailHTML(weather, recommendations, audioSummaries, nouReleases, cabinAvailability));
      logger.info(`🧪 Dry run: e-post ikke sendt, skrevet til ${out} (emne: ${subject0})`);
      return true;
    }
    if (!mailjetAuth) {
      throw new Error('Mailjet not configured');
    }

    try {
      const subject = `☀️ God morgen! Værvarsling + oppdateringer ${moment().tz(config.schedule.timezone).format('D. MMM')}`;
      const htmlPart = this.createDigestEmailHTML(weather, recommendations, audioSummaries, nouReleases, cabinAvailability);
      const textPart = this.createDigestEmailText(weather, recommendations, audioSummaries, nouReleases, cabinAvailability);

      const emailData = {
        Messages: [{
          From: {
            Email: config.email.from,
            Name: 'Morning Digest'
          },
          To: [{ Email: config.email.to }],
          Subject: subject,
          HTMLPart: htmlPart,
          TextPart: textPart
        }]
      };

      const response = await axios.post('https://api.mailjet.com/v3.1/send', emailData, {
        headers: {
          'Authorization': `Basic ${mailjetAuth}`,
          'Content-Type': 'application/json'
        },
        timeout: 30000
      });

      if (response.data.Messages && response.data.Messages[0].Status === 'success') {
        const messageId = response.data.Messages[0].To[0].MessageID;
        logger.info(`✅ Digest email sent! Message ID: ${messageId}`);
        return true;
      } else {
        logger.error(`Digest email failed: ${JSON.stringify(response.data)}`);
        return false;
      }
    } catch (error) {
      logger.error(`Digest email error: ${error.message}`);
      throw error;
    }
  }

  createDigestEmailHTML(weather, recommendations, audioSummaries, nouReleases, cabinAvailability) {
    const date = moment().tz(config.schedule.timezone).format('dddd, D. MMMM YYYY');

    let html = `<!DOCTYPE html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Morgensammendrag</title></head>
<body style="margin:0;padding:0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f5f7fa;">
<div style="max-width:650px;margin:20px auto;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,0.1);">`;

    // Header
    html += `<div style="background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);padding:30px 20px;text-align:center;color:#fff;">
<h1 style="margin:0;font-size:24px;font-weight:600;">God morgen! ☀️</h1>
<p style="margin:10px 0 0;opacity:0.9;font-size:14px;">${date}</p></div>`;

    // Weather Section
    html += `<div style="padding:20px;">
<h2 style="color:#667eea;font-size:20px;margin:0 0 15px;">🌤️ Været i dag</h2>
<div style="display:flex;gap:10px;margin-bottom:20px;">
<div style="flex:1;background:#f8f9fa;padding:15px;border-radius:8px;text-align:center;">
<div style="font-size:28px;font-weight:600;color:#2d3748;">${weather.maxTemp}°</div>
<div style="font-size:12px;color:#718096;">Max</div></div>
<div style="flex:1;background:#f8f9fa;padding:15px;border-radius:8px;text-align:center;">
<div style="font-size:28px;font-weight:600;color:#2d3748;">${weather.minTemp}°</div>
<div style="font-size:12px;color:#718096;">Min</div></div>
<div style="flex:1;background:#f8f9fa;padding:15px;border-radius:8px;text-align:center;">
<div style="font-size:28px;font-weight:600;color:#2d3748;">${weather.totalPrecipitation}</div>
<div style="font-size:12px;color:#718096;">mm regn</div></div></div>
<div style="background:#f0f4ff;border-left:4px solid #667eea;padding:15px;border-radius:0 8px 8px 0;">
${recommendations.recommendations.map(r => `<div style="margin:5px 0;font-size:14px;">${r}</div>`).join('')}</div></div>`;

    // Audio Section
    if (audioSummaries.length > 0) {
      html += `<div style="padding:20px;border-top:2px solid #e2e8f0;">
<h2 style="color:#667eea;font-size:20px;margin:0 0 15px;">🎙️ Audio sammendrag (siste 24t)</h2>`;
      audioSummaries.slice(0, 5).forEach(audio => {
        html += `<div style="background:#f8f9fa;padding:15px;border-radius:8px;margin-bottom:15px;">
<div style="font-weight:600;color:#2d3748;margin-bottom:5px;">${audio.program}${audio.episodeTitle ? ` - ${audio.episodeTitle}` : ''}</div>
<div style="font-size:12px;color:#718096;margin-bottom:10px;">${audio.timestamp}</div>
<div style="font-size:14px;color:#4a5568;line-height:1.5;">${audio.summary.substring(0, 200)}...</div>
${audio.keyTopics && audio.keyTopics.length > 0 ? `<div style="margin-top:10px;">
${audio.keyTopics.slice(0, 3).map(topic => `<span style="background:#e3f2fd;color:#1565c0;padding:4px 8px;margin:2px;border-radius:12px;display:inline-block;font-size:11px;">${topic}</span>`).join('')}</div>` : ''}</div>`;
      });
      html += `</div>`;
    }

    // NOU Section
    if (nouReleases.length > 0) {
      html += `<div style="padding:20px;border-top:2px solid #e2e8f0;">
<h2 style="color:#667eea;font-size:20px;margin:0 0 15px;">🏛️ Nye NOU-er (siste 24t)</h2>`;
      nouReleases.forEach(nou => {
        html += `<div style="background:#f8f9fa;padding:15px;border-radius:8px;margin-bottom:10px;">
<div style="font-weight:600;color:#2d3748;margin-bottom:5px;">${nou.nouNumber || 'NOU'} - ${nou.title}</div>
<div style="font-size:12px;color:#718096;margin-bottom:5px;">${moment(nou.processedAt).tz(config.schedule.timezone).format('DD.MM.YYYY HH:mm')}</div>
<a href="${nou.link}" style="color:#667eea;text-decoration:none;font-size:13px;">Les mer →</a></div>`;
      });
      html += `</div>`;
    }

    // Cabin Section
    if (cabinAvailability.lagoya || cabinAvailability.dnt) {
      html += `<div style="padding:20px;border-top:2px solid #e2e8f0;">
<h2 style="color:#667eea;font-size:20px;margin:0 0 15px;">🏠 Hyttetilgjengelighet</h2>`;

      if (cabinAvailability.lagoya) {
        html += `<div style="margin-bottom:15px;"><h3 style="font-size:16px;color:#2d3748;margin:0 0 10px;">Lågøya</h3>`;
        if (cabinAvailability.lagoya.availableCount > 0) {
          html += `<div style="background:#d4edda;border-left:4px solid #28a745;padding:12px;border-radius:0 8px 8px 0;">
<strong>✅ ${cabinAvailability.lagoya.availableCount} tilgjengelige</strong> av ${cabinAvailability.lagoya.totalChecked} sjekket</div>`;
          cabinAvailability.lagoya.results.filter(r => r.isAvailable).slice(0, 3).forEach(cabin => {
            html += `<div style="background:#f8f9fa;padding:10px;margin-top:8px;border-radius:8px;font-size:13px;">
${cabin.cabin}: ${cabin.startDate} til ${cabin.endDate} <a href="${cabin.url}" style="color:#667eea;text-decoration:none;margin-left:10px;">Book →</a></div>`;
          });
        } else {
          html += `<div style="background:#f8f9fa;padding:12px;border-radius:8px;color:#718096;font-size:14px;">Ingen tilgjengelige hytter</div>`;
        }
        html += `</div>`;
      }

      if (cabinAvailability.dnt) {
        html += `<div><h3 style="font-size:16px;color:#2d3748;margin:0 0 10px;">DNT</h3>`;
        if (cabinAvailability.dnt.availableCount > 0) {
          html += `<div style="background:#d4edda;border-left:4px solid #28a745;padding:12px;border-radius:0 8px 8px 0;">
<strong>✅ ${cabinAvailability.dnt.availableCount} tilgjengelige</strong> av ${cabinAvailability.dnt.totalChecked} sjekket</div>`;
          cabinAvailability.dnt.results.filter(r => r.isAvailable).slice(0, 3).forEach(cabin => {
            html += `<div style="background:#f8f9fa;padding:10px;margin-top:8px;border-radius:8px;font-size:13px;">
${cabin.cabin}: ${cabin.startDate} til ${cabin.endDate} <a href="${cabin.url}" style="color:#667eea;text-decoration:none;margin-left:10px;">Book →</a></div>`;
          });
        } else {
          html += `<div style="background:#f8f9fa;padding:12px;border-radius:8px;color:#718096;font-size:14px;">Ingen tilgjengelige hytter</div>`;
        }
        html += `</div>`;
      }

      html += `</div>`;
    }

    // Footer
    html += `<div style="background:#f8f9fa;padding:15px;text-align:center;border-top:1px solid #e2e8f0;font-size:12px;color:#718096;">
<p style="margin:0;">Morgensammendrag generert av Weather Bot</p>
<p style="margin:5px 0 0;">Værdata: Yr.no | Audio: Claude AI | Sendt via Mailjet</p></div></div></body></html>`;

    return html;
  }

  createDigestEmailText(weather, recommendations, audioSummaries, nouReleases, cabinAvailability) {
    const date = moment().tz(config.schedule.timezone).format('dddd, D. MMMM YYYY');

    let text = `☀️ GOD MORGEN - DAGENS SAMMENDRAG\n${date}\n\n${'='.repeat(60)}\n🌤️ VÆRET I DAG\n${'='.repeat(60)}\n\n`;
    text += `Temperatur: ${weather.minTemp}°C - ${weather.maxTemp}°C\nNedbør: ${weather.totalPrecipitation} mm\nVind: ${weather.maxWind} m/s\n\n`;
    text += `ANBEFALINGER:\n${recommendations.recommendations.map(r => `• ${r}`).join('\n')}\n\n`;

    if (audioSummaries.length > 0) {
      text += `${'='.repeat(60)}\n🎙️ AUDIO SAMMENDRAG (siste 24t)\n${'='.repeat(60)}\n\n`;
      audioSummaries.slice(0, 5).forEach(audio => {
        text += `${audio.program}${audio.episodeTitle ? ` - ${audio.episodeTitle}` : ''}\n${audio.timestamp}\n\n${audio.summary.substring(0, 300)}...\n\nHovedtemaer: ${audio.keyTopics ? audio.keyTopics.join(', ') : 'Ingen'}\n\n---\n\n`;
      });
    }

    if (nouReleases.length > 0) {
      text += `${'='.repeat(60)}\n🏛️ NYE NOU-ER (siste 24t)\n${'='.repeat(60)}\n\n`;
      nouReleases.forEach(nou => {
        text += `${nou.nouNumber || 'NOU'} - ${nou.title}\nPublisert: ${moment(nou.processedAt).tz(config.schedule.timezone).format('DD.MM.YYYY HH:mm')}\n${nou.link}\n\n`;
      });
    }

    if (cabinAvailability.lagoya || cabinAvailability.dnt) {
      text += `${'='.repeat(60)}\n🏠 HYTTETILGJENGELIGHET\n${'='.repeat(60)}\n\n`;

      if (cabinAvailability.lagoya) {
        text += `LÅGØYA:\n${cabinAvailability.lagoya.availableCount > 0 ?
          `✅ ${cabinAvailability.lagoya.availableCount} tilgjengelige hytter funnet\n` +
          cabinAvailability.lagoya.results.filter(r => r.isAvailable).slice(0, 3).map(c =>
            `  • ${c.cabin}: ${c.startDate} til ${c.endDate}\n    ${c.url}`
          ).join('\n')
          : 'Ingen tilgjengelige hytter'}\n\n`;
      }

      if (cabinAvailability.dnt) {
        text += `DNT:\n${cabinAvailability.dnt.availableCount > 0 ?
          `✅ ${cabinAvailability.dnt.availableCount} tilgjengelige hytter funnet\n` +
          cabinAvailability.dnt.results.filter(r => r.isAvailable).slice(0, 3).map(c =>
            `  • ${c.cabin}: ${c.startDate} til ${c.endDate}\n    ${c.url}`
          ).join('\n')
          : 'Ingen tilgjengelige hytter'}\n`;
      }
    }

    text += `\n---\nMorgensammendrag generert av Weather Bot\nVærdata: Yr.no | Audio: Claude AI | Sendt via Mailjet`;

    return text.trim();
  }
}

// ============================================================================
// MAIN APPLICATION
// ============================================================================

logger.info('🌤️ Weather Bot Starting...');
logger.info(`Location: ${config.weather.locationName} (${config.weather.latitude}, ${config.weather.longitude})`);
logger.info(`Email: ${config.email.from} → ${config.email.to}`);

// Validate configuration
if (!mailjetAuth && !DRY_RUN) {
  logger.error('❌ MAILJET_API_KEY and MAILJET_API_SECRET must be set');
  process.exit(1);
}

// Kjør én gang og avslutt (tidsplanen styres av GitHub Actions)
new WeatherBot().sendMorningDigest()
  .then(() => process.exit(0))
  .catch(() => process.exit(1));
