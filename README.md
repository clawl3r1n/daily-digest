# Daily Digest - Your Automated Morning Briefing ☀️

This Python application compiles a personalized morning summary containing your weather forecast, calendar agenda, tech news, and market updates, then sends it directly to your Telegram.

## Features
- 🌦️ **Weather**: Get today's forecast for your city.
- 📅 **Calendar**: Pulls your day's agenda from Google Calendar.
- 📰 **News**: Fetches top headlines from your favorite RSS feeds (Hacker News, TechCrunch, etc.).
- 📈 **Markets**: Tracks specified stocks or crypto symbols (e.g., AAPL, BTC-USD).
- ⏰ **Scheduler**: Runs automatically every morning at your specified time.

## Setup

### 1. Prerequisites
- Python 3.8+
- A Google Cloud Project with Calendar API enabled (for `credentials.json`).
- A Telegram Bot Token (from @BotFather).

### 2. Installation
```bash
git clone https://github.com/clawl3r1n/daily-digest.git
cd daily-digest
pip install -r requirements.txt
```

### 3. Configuration
Create a `.env` file based on the example:
```bash
cp .env.example .env
```

Edit `.env` with your details:
- `TELEGRAM_BOT_TOKEN`: Your bot token.
- `TELEGRAM_CHAT_ID`: Your user ID (get it from @userinfobot).
- `WEATHER_API_KEY`: OpenWeatherMap API key.
- `CITY`: Your city (e.g., "London,UK").
- `STOCKS`: Comma-separated symbols (e.g., "AAPL,BTC-USD").
- `RSS_FEEDS`: Comma-separated URLs.

### 4. Google Calendar Auth
1. Place your `credentials.json` in the root folder.
2. Run the script once locally to generate `token.json` (browser login required).

### 5. Running
```bash
python main.py
```
The script will stay running and trigger the digest at 8:00 AM daily.

## Docker Support
Build and run easily with Docker:
```bash
docker build -t daily-digest .
docker run -d --env-file .env -v $(pwd)/token.json:/app/token.json daily-digest
```
