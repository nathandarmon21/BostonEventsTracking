#!/usr/bin/env python3
"""
Boston AI Events Tracker
Monitors AI-related events in Boston/Cambridge and sends weekly email digests.
"""

import schedule
import time
import json
import os
import sys
import argparse
from datetime import datetime
import logging
import pytz

from scrapers import scrape_all_events
from event_processor import EventProcessor
from data_storage import EventStorage
from email_sender import EmailSender

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('events_tracker.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class EventsTracker:
    """Main application class for tracking events."""

    def __init__(self, config_file='config.json'):
        self.config = self.load_config(config_file)
        self.storage = EventStorage()
        self.processor = EventProcessor()

        # Initialize email sender if config is available
        self.email_sender = None
        if self.config:
            self.email_sender = EmailSender(
                gmail_user=self.config.get('gmail_user'),
                gmail_app_password=self.config.get('gmail_app_password'),
                recipient=self.config.get('recipient_email', 'nathandarmon21@gmail.com')
            )

    def load_config(self, config_file):
        """Load configuration from JSON file."""
        if not os.path.exists(config_file):
            logger.warning(f"Config file {config_file} not found. Email functionality will be disabled.")
            logger.warning("Create config.json with gmail_user and gmail_app_password to enable emails.")
            return None

        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            logger.info("Configuration loaded successfully")
            return config
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return None

    def run_scraping_cycle(self):
        """Run a complete scraping and processing cycle."""
        logger.info("=" * 60)
        logger.info("Starting scraping cycle...")
        logger.info("=" * 60)

        try:
            # Scrape all events
            logger.info("Scraping events from all sources...")
            events = scrape_all_events()
            logger.info(f"Scraped {len(events)} total events")

            # Process events to identify influential speakers
            logger.info("Processing events to identify influential speakers...")
            processed_events = self.processor.process_events(events)

            # Save all events
            events_dict = [e.to_dict() for e in processed_events]
            self.storage.save_events(events_dict)

            # Get influential events
            influential_events = self.processor.filter_influential(processed_events)
            logger.info(f"Found {len(influential_events)} influential events")

            # Log influential events
            if influential_events:
                logger.info("Influential events found:")
                for event in influential_events[:5]:  # Log top 5
                    speakers = ", ".join(event.speakers) if event.speakers else "TBD"
                    logger.info(f"  - {event.date.strftime('%Y-%m-%d') if event.date else 'TBD'}: "
                                f"{speakers} at {event.source}")

            logger.info("Scraping cycle completed successfully")
            logger.info("=" * 60)

            return influential_events

        except Exception as e:
            logger.error(f"Error in scraping cycle: {e}", exc_info=True)
            return []

    def send_weekly_digest(self):
        """Send weekly email digest of influential events."""
        logger.info("Preparing to send weekly digest...")

        if not self.email_sender:
            logger.error("Email sender not configured. Skipping email.")
            return

        try:
            # Get influential events
            influential_events = self.storage.get_influential_events()

            if influential_events:
                logger.info(f"Sending digest with {len(influential_events)} influential events")
            else:
                logger.info("No influential events to send, sending empty digest")

            # Send email
            success = self.email_sender.send_email(influential_events)

            if success:
                logger.info("✅ Weekly digest sent successfully!")
            else:
                logger.error("❌ Failed to send weekly digest")

        except Exception as e:
            logger.error(f"Error sending weekly digest: {e}", exc_info=True)

    def run_weekly_task(self):
        """Run the weekly task: scrape events and send digest."""
        logger.info("🔔 Running weekly task (Monday 7am EST)")

        # First, scrape fresh data
        self.run_scraping_cycle()

        # Then send the digest
        self.send_weekly_digest()

    def test_email(self):
        """Send a test email to verify configuration."""
        if not self.email_sender:
            logger.error("Email sender not configured. Cannot send test email.")
            logger.error("Please create config.json with your Gmail credentials.")
            return False

        logger.info("Sending test email...")
        success = self.email_sender.send_test_email()

        if success:
            logger.info("✅ Test email sent successfully! Check your inbox.")
        else:
            logger.error("❌ Failed to send test email. Check your Gmail credentials.")

        return success

    def run_scheduler(self):
        """Run the scheduler that executes tasks every Monday at 7am EST."""
        logger.info("🚀 Boston AI Events Tracker started")
        logger.info("📅 Scheduled to run every Monday at 7:00 AM EST")

        # Schedule the weekly task
        schedule.every().monday.at("07:00").do(self.run_weekly_task)

        # Also run a daily scraping cycle (without email) to keep data fresh
        schedule.every().day.at("02:00").do(self.run_scraping_cycle)

        logger.info("Waiting for scheduled tasks...")
        logger.info("Press Ctrl+C to stop")

        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("Tracker stopped by user")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Boston AI Events Tracker')
    parser.add_argument('--run-once', action='store_true',
                        help='Run scraping once and exit (no email)')
    parser.add_argument('--send-digest', action='store_true',
                        help='Send email digest immediately with current data')
    parser.add_argument('--test-email', action='store_true',
                        help='Send a test email to verify configuration')
    parser.add_argument('--config', default='config.json',
                        help='Path to config file (default: config.json)')

    args = parser.parse_args()

    # Create tracker instance
    tracker = EventsTracker(config_file=args.config)

    if args.test_email:
        # Send test email
        tracker.test_email()

    elif args.run_once:
        # Run scraping once
        logger.info("Running one-time scraping cycle...")
        tracker.run_scraping_cycle()
        logger.info("Done. Check events_data.csv for results.")

    elif args.send_digest:
        # Send digest with current data
        logger.info("Sending digest with current data...")
        tracker.send_weekly_digest()

    else:
        # Run scheduler (default behavior)
        tracker.run_scheduler()


if __name__ == '__main__':
    main()
