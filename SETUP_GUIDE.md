# Setup Guide for Boston AI Events Tracker

## Quick Start

Follow these steps to get the tracker up and running:

### 1. Install Python (if not already installed)

This requires Python 3.7 or higher. Check your version:
```bash
python3 --version
```

### 2. Install Dependencies

```bash
cd /home/user/BostonEventsTracking
pip install -r requirements.txt
```

### 3. Set Up Gmail App Password

Since this uses Gmail to send emails, you need to create an "App Password":

1. **Go to your Google Account**: https://myaccount.google.com/
2. **Enable 2-Factor Authentication** (if not already enabled):
   - Go to Security → 2-Step Verification
   - Follow the prompts to set it up
3. **Create an App Password**:
   - Go to Security → 2-Step Verification → App passwords
   - Select "Mail" and "Other (Custom name)"
   - Name it "Boston Events Tracker"
   - Click "Generate"
   - **Copy the 16-character password** (it looks like: `abcd efgh ijkl mnop`)

### 4. Create Configuration File

Copy the example config and fill in your details:

```bash
cp config.example.json config.json
```

Edit `config.json` and add your information:
```json
{
  "gmail_user": "your-actual-email@gmail.com",
  "gmail_app_password": "abcd efgh ijkl mnop",
  "recipient_email": "nathandarmon21@gmail.com"
}
```

**Important**: Replace `your-actual-email@gmail.com` with the Gmail address you created the app password for, and paste the 16-character app password (remove spaces).

### 5. Test the Setup

Send a test email to make sure everything works:

```bash
python3 main.py --test-email
```

You should receive a test email at nathandarmon21@gmail.com within a minute.

### 6. Try a Test Run

Run the scraper once to see what events it finds:

```bash
python3 main.py --run-once
```

This will:
- Scrape all the event sources
- Identify influential speakers
- Save results to `events_data.csv` (you can open this in Excel)
- NOT send an email (just for testing)

### 7. Send a Test Digest

To send an actual digest email with the current data:

```bash
python3 main.py --send-digest
```

### 8. Run Continuously

To start the tracker running continuously (it will send emails every Monday at 7am EST):

```bash
python3 main.py
```

**To keep it running permanently**, you have a few options:

#### Option A: Use screen/tmux (recommended for servers)
```bash
screen -S events-tracker
python3 main.py
# Press Ctrl+A, then D to detach
# To reattach later: screen -r events-tracker
```

#### Option B: Use nohup
```bash
nohup python3 main.py &
```

#### Option C: Set up as cron job
```bash
crontab -e
```
Add this line:
```
@reboot cd /home/user/BostonEventsTracking && /usr/bin/python3 main.py >> tracker.log 2>&1 &
```

## How It Works

### Schedule

- **Every Monday at 7:00 AM EST**: Scrapes all sources and sends email digest
- **Every day at 2:00 AM EST**: Scrapes sources to keep data fresh (no email)

### What Gets Tracked

The tracker monitors these sources for AI-related events:
- MIT Events Calendar
- MIT Media Lab
- Harvard Events
- Berkman Klein Center
- Belfer Center (Harvard Kennedy School)
- Shorenstein Center
- Institute of Politics
- Boston University events
- Boston College events
- Tufts University events
- Eventbrite (Boston/Cambridge)
- Harvard Book Store
- Brookline Booksmith

### How Influential Speakers Are Identified

Events are prioritized into three levels:

1. **🔴 TOP PRIORITY** - Speakers from your VIP list (Sam Altman, Demis Hassabis, etc.)
2. **🟠 HIGH PRIORITY** - People with influential positions (CEOs, government officials, etc.)
3. **🔵 NOTABLE** - Events from relevant organizations (OpenAI, Anthropic, etc.)

### Data Files

- `events_data.csv` - All events in Excel-friendly format (easy to browse)
- `events_data.json` - Same data in JSON format
- `events_tracker.log` - Log file of all tracker activity

## Troubleshooting

### "Authentication failed" when sending email
- Make sure you're using an App Password, not your regular Gmail password
- Check that 2-Factor Authentication is enabled on your Google account
- Verify the email address in config.json matches the account with the app password

### "No module named 'requests'" or similar
- Run: `pip install -r requirements.txt`

### Emails not being sent on Monday
- Make sure the tracker is running continuously
- Check the log file: `tail -f events_tracker.log`
- Verify your system time is correct

### Need to stop the tracker
- Press Ctrl+C if running in foreground
- If using screen: `screen -r events-tracker` then Ctrl+C
- If using nohup: `ps aux | grep main.py` then `kill <PID>`

## Customization

### Add More People to Track

Edit `influential_people.py` and add names to the `PRIORITY_SPEAKERS` list.

### Change Email Schedule

Edit `main.py`, find this line:
```python
schedule.every().monday.at("07:00").do(self.run_weekly_task)
```

Change to whatever day/time you want (uses 24-hour format).

### Add More Event Sources

Create a new scraper class in `scrapers.py` following the existing examples, then add it to the `get_all_scrapers()` function.

## Need Help?

Check the log file for detailed information:
```bash
tail -f events_tracker.log
```

Common commands:
- `python3 main.py --test-email` - Test email sending
- `python3 main.py --run-once` - Scrape once without sending email
- `python3 main.py --send-digest` - Send digest immediately
- `python3 main.py` - Run scheduler continuously
