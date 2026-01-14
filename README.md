# Boston AI Events Tracker

Automatically tracks AI-related events in Boston/Cambridge area featuring influential speakers and sends weekly email digests every Monday at 7am EST.

## Features

- Scrapes events from MIT, Harvard, BU, BC, Tufts and affiliated centers
- Identifies influential AI/policy speakers
- Tracks bookstores, radio stations, and conference venues
- Sends weekly email summaries to nathandarmon21@gmail.com
- Stores event data in accessible CSV format

## Setup

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Gmail (One-time setup)

You need to set up a Gmail App Password to send emails:

1. Go to your Google Account settings
2. Enable 2-Factor Authentication if not already enabled
3. Go to Security → 2-Step Verification → App passwords
4. Generate a new app password for "Mail"
5. Copy the 16-character password

### 3. Create Configuration File

Create a file named `config.json` in this directory:

```json
{
  "gmail_user": "your-gmail@gmail.com",
  "gmail_app_password": "your-16-char-app-password",
  "recipient_email": "nathandarmon21@gmail.com"
}
```

### 4. Run the Tracker

**Option A: Run once (for testing)**
```bash
python main.py --run-once
```

**Option B: Run continuously (sends emails every Monday at 7am EST)**
```bash
python main.py
```

**Option C: Set up as a system service (recommended for production)**

On Linux/Mac, you can set this up as a cron job:
```bash
crontab -e
```

Add this line to run at startup:
```
@reboot cd /home/user/BostonEventsTracking && python main.py &
```

Or run it manually in a screen/tmux session.

## How It Works

1. **Event Scraping**: Checks multiple sources for upcoming AI-related events
2. **Speaker Detection**: Identifies high-profile speakers using a curated list and pattern matching
3. **Email Digest**: Sends prioritized summary every Monday at 7am EST
4. **Data Storage**: Maintains CSV file with all discovered events

## Monitored Sources

- MIT Events, Media Lab
- Harvard Events, Berkman Klein Center, Belfer Center, Shorenstein Center, Institute of Politics
- Boston University, Boston College, Tufts University
- Local bookstores (Harvard Book Store, Brookline Booksmith)
- Eventbrite (Boston/Cambridge area)
- Major AI conferences

## Data Files

- `events_data.csv`: All tracked events in spreadsheet format (can open in Excel/Google Sheets)
- `events_data.json`: Same data in JSON format for programmatic access
