# 🌤️ Weather Bot

Daily weather forecast with smart recommendations delivered to your inbox every morning.

## Features

- 🌡️ **24-hour forecast** from Yr.no (MET Norway)
- 📧 **Beautiful HTML email** with weather stats and recommendations
- 🤖 **Smart suggestions** - umbrella, clothing, bike weather
- ⏰ **Daily schedule** - default 7 AM, fully configurable
- 📊 **Weather analysis** - temp, precipitation, wind
- 🎨 **Clean design** - gradient header, responsive layout

## Installation

```bash
cd ~/weather-bot

# Install dependencies
npm install

# Create .env file
cp .env.example .env
nano .env
```

## Configuration

Edit `.env`:

```env
# Mailjet (same credentials as other bots)
MAILJET_API_KEY=your_key
MAILJET_API_SECRET=your_secret

# Email
EMAIL_FROM=your-email@example.com
EMAIL_TO=recipient@example.com

# Location (default: Oslo)
LATITUDE=59.91
LONGITUDE=10.75
LOCATION_NAME=Oslo

# Schedule (default: 7 AM daily)
# SCHEDULE=0 7 * * *
```

### Finding Your Coordinates

Visit [latlong.net](https://www.latlong.net/) or use Google Maps:
- Right-click on your location
- Select coordinates to copy
- Format: `LATITUDE=59.91` `LONGITUDE=10.75`

## Usage

### Run Directly

```bash
npm start
```

### Run with PM2 (Recommended)

```bash
# Start
npm run pm2

# View logs
npm run pm2:logs

# Restart
npm run pm2:restart

# Stop
npm run pm2:stop
```

## Email Preview

Each morning you'll receive:

**Header:**
- Weather emoji (☀️/☔/🌤️ etc.)
- Location name
- Date

**Weather Stats:**
- Max temperature
- Min temperature  
- Total precipitation (mm)

**Recommendations:**
- ☔ Umbrella needed / not needed
- 🌡️ Clothing advice based on temp
- 💨 Wind warnings
- 🚴 Bike weather assessment

**Footer:**
- Attribution to Yr.no (required by API terms)

## Recommendations Logic

### Rain
- **>5mm or >4 hours**: Definitely bring umbrella ☔
- **1-5mm**: Bring umbrella just in case 🌂
- **<1mm**: No umbrella needed ☀️

### Temperature
- **>20°C**: Dress light 🌡️
- **<5°C**: Dress warm 🧥
- **<15°C**: Bring jacket 🧣

### Wind
- **>15 m/s**: Very windy, secure hat 💨
- **>10 m/s**: Windy, zip up jacket 🌬️

### Bike Weather
- **Perfect**: <1mm rain, <10 m/s wind, >0°C 🚴
- **Not ideal**: >5mm rain or >15 m/s wind 🚗

## Scheduling

Default: `0 7 * * *` (7 AM daily)

Change in `.env`:
```env
SCHEDULE=0 8 * * 1-5  # 8 AM weekdays only
SCHEDULE=30 6 * * *   # 6:30 AM daily
SCHEDULE=0 7,19 * * * # 7 AM and 7 PM
```

## Yr.no API Compliance

This bot complies with [Yr.no API Terms of Service](https://developer.yr.no/doc/TermsOfService/):
- ✅ Identifies via User-Agent header
- ✅ Uses HTTPS only
- ✅ Rate limit safe (1 request/day << 20/second limit)
- ✅ Proper attribution in email footer
- ✅ Licensed under CC BY 4.0

## Logs

```bash
# Real-time logs
pm2 logs weather-bot

# Application logs
tail -f logs/combined.log

# Errors only
tail -f logs/error.log
```

## Troubleshooting

### No Email Received

1. Check Mailjet credentials in `.env`
2. Check logs: `pm2 logs weather-bot --lines 50`
3. Verify schedule triggered: check `combined.log` for "Weather check started"

### Wrong Location

1. Verify coordinates in `.env` are correct (decimal format)
2. Check [latlong.net](https://www.latlong.net/) for accurate coords
3. Restart: `pm2 restart weather-bot`

### API Errors

- Yr.no API requires proper User-Agent (automatically configured)
- Check internet connectivity
- Verify HTTPS access (HTTP will fail)

## Customization

### Change Schedule

Edit `.env`:
```env
SCHEDULE=0 6 * * *    # 6 AM
SCHEDULE=0 */6 * * *  # Every 6 hours
SCHEDULE=0 7 * * 1-5  # Weekdays only
```

### Different Location

Edit `.env`:
```env
LATITUDE=60.39
LONGITUDE=5.32
LOCATION_NAME=Bergen
```

## Project Structure

```
weather-bot/
├── index.js              # Main application (~350 lines)
├── package.json
├── .env                  # Your configuration
├── .env.example
├── ecosystem.config.js   # PM2 config
├── README.md
├── logs/
│   ├── combined.log
│   ├── out.log
│   └── error.log
└── data/                 # (unused, for future features)
```

## Future Enhancements

Ideas for expansion:
- Weekend cabin recommendations (combine with cabin-checkers)
- Pollen warnings (requires additional API)
- Extreme weather alerts
- Weekly forecast on Sundays
- Historical comparisons

## Dependencies

- **axios**: HTTP client for Yr.no API and Mailjet
- **winston**: Logging framework
- **moment-timezone**: Date/time with timezone support
- **node-cron**: Cron job scheduling
- **dotenv**: Environment variables

## Related Projects

- [nou-monitor](../nou-monitor) - NOU release notifications
- [audio-monitor](../audio-monitor) - Radio/podcast monitor
- [cabin-checkers](../cabin-checkers) - Cabin availability

## License

ISC

## Credits

Weather data provided by [Yr.no](https://www.yr.no), delivered by the [Norwegian Meteorological Institute](https://www.met.no/) and [NRK](https://www.nrk.no/).
