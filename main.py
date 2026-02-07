import os
import schedule
import time
import requests
import feedparser
import yfinance as yf
from datetime import datetime
from dotenv import load_dotenv
import telegram
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import pytz

load_dotenv()

# --- Config ---
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
CITY = os.getenv("CITY")
STOCKS = os.getenv("STOCKS").split(",")
RSS_FEEDS = os.getenv("RSS_FEEDS").split(",")
CALENDAR_ID = os.getenv("CALENDAR_ID")
TIMEZONE = os.getenv("TIMEZONE")
SCHEDULE_TIME = os.getenv("SCHEDULE_TIME")

SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']

def get_weather():
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={WEATHER_API_KEY}&units=metric"
        response = requests.get(url).json()
        temp = response['main']['temp']
        desc = response['weather'][0]['description'].capitalize()
        return f"🌦️ {temp:.1f}°C, {desc} in {CITY}"
    except Exception as e:
        return f"🌦️ Weather Unavailable ({str(e)})"

def get_agenda():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    try:
        service = build('calendar', 'v3', credentials=creds)
        now = datetime.utcnow().isoformat() + 'Z'
        events_result = service.events().list(calendarId=CALENDAR_ID, timeMin=now,
                                              maxResults=5, singleEvents=True,
                                              orderBy='startTime').execute()
        events = events_result.get('items', [])
        
        agenda_items = []
        if not events:
            return "📅 No upcoming events found."
        
        for event in events:
            start = event['start'].get('dateTime', event['start'].get('date'))
            summary = event['summary']
            # Simple format: 10:00 - Meeting
            time_str = datetime.fromisoformat(start).strftime('%H:%M') if 'T' in start else "All Day"
            agenda_items.append(f"• {time_str}: {summary}")
            
        return "📅 **Today's Agenda:**\n" + "\n".join(agenda_items)

    except Exception as e:
        return f"📅 Calendar Error: {str(e)}"

def get_news():
    headlines = []
    for feed_url in RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
            source = feed.feed.title
            # Top 2 from each source
            for entry in feed.entries[:2]:
                headlines.append(f"• [{source}] {entry.title}")
        except:
            continue
    return "📰 **Top Headlines:**\n" + "\n".join(headlines)

def get_markets():
    market_data = []
    for symbol in STOCKS:
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="1d")
            if not hist.empty:
                close = hist['Close'].iloc[-1]
                # Calculate change manually if needed or just show price
                market_data.append(f"• {symbol}: ${close:.2f}")
        except:
            market_data.append(f"• {symbol}: N/A")
            
    return "📈 **Markets:**\n" + "\n".join(market_data)

async def send_digest():
    print("Generating digest...")
    weather = get_weather()
    agenda = get_agenda()
    news = get_news()
    markets = get_markets()
    
    message = f"""
☀️ **Good Morning! Here is your Daily Digest:**

{weather}

{agenda}

{news}

{markets}

Have a productive day! 🚀
    """
    
    bot = telegram.Bot(token=TELEGRAM_BOT_TOKEN)
    await bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=message, parse_mode='Markdown')
    print("Digest sent!")

def job():
    import asyncio
    asyncio.run(send_digest())

if __name__ == "__main__":
    print(f"Daily Digest Bot Started. Scheduled for {SCHEDULE_TIME} ({TIMEZONE})...")
    
    # Schedule logic
    tz = pytz.timezone(TIMEZONE)
    # Simple schedule loop
    schedule.every().day.at(SCHEDULE_TIME).do(job)
    
    while True:
        schedule.run_pending()
        time.sleep(60)
