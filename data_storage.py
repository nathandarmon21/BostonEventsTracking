"""
Data storage and management for events.
"""

import json
import csv
from datetime import datetime
from typing import List, Dict
import os
import logging

logger = logging.getLogger(__name__)


class EventStorage:
    """Manages storage and retrieval of event data."""

    def __init__(self, json_file="events_data.json", csv_file="events_data.csv"):
        self.json_file = json_file
        self.csv_file = csv_file

    def save_events(self, events: List[Dict]):
        """Save events to both JSON and CSV formats."""
        # Save to JSON
        try:
            with open(self.json_file, 'w', encoding='utf-8') as f:
                json.dump(events, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved {len(events)} events to {self.json_file}")
        except Exception as e:
            logger.error(f"Error saving JSON: {e}")

        # Save to CSV
        try:
            if events:
                with open(self.csv_file, 'w', newline='', encoding='utf-8') as f:
                    fieldnames = ['date_str', 'speakers', 'title', 'location', 'source',
                                  'url', 'is_influential', 'priority_level', 'influence_reason',
                                  'description']
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()

                    for event in events:
                        row = {
                            'date_str': event.get('date_str', 'TBD'),
                            'speakers': ', '.join(event.get('speakers', [])),
                            'title': event.get('title', ''),
                            'location': event.get('location', ''),
                            'source': event.get('source', ''),
                            'url': event.get('url', ''),
                            'is_influential': event.get('is_influential', False),
                            'priority_level': event.get('priority_level', 0),
                            'influence_reason': event.get('influence_reason', ''),
                            'description': event.get('description', '')[:200],  # Truncate long descriptions
                        }
                        writer.writerow(row)

                logger.info(f"Saved {len(events)} events to {self.csv_file}")
        except Exception as e:
            logger.error(f"Error saving CSV: {e}")

    def load_events(self) -> List[Dict]:
        """Load events from JSON file."""
        try:
            if os.path.exists(self.json_file):
                with open(self.json_file, 'r', encoding='utf-8') as f:
                    events = json.load(f)
                logger.info(f"Loaded {len(events)} events from {self.json_file}")
                return events
        except Exception as e:
            logger.error(f"Error loading events: {e}")

        return []

    def get_upcoming_events(self, days_ahead=30) -> List[Dict]:
        """Get events happening in the next N days."""
        events = self.load_events()
        upcoming = []

        cutoff_date = datetime.now()

        for event in events:
            # If date is None or in the future, include it
            if event.get('date'):
                try:
                    event_date = datetime.fromisoformat(event['date'])
                    if event_date >= cutoff_date:
                        upcoming.append(event)
                except:
                    # If date parsing fails, include it anyway
                    upcoming.append(event)
            else:
                # No date specified, include it
                upcoming.append(event)

        return upcoming

    def get_influential_events(self) -> List[Dict]:
        """Get only influential events, sorted by priority."""
        events = self.load_events()
        influential = [e for e in events if e.get('is_influential', False)]

        # Sort by priority level (1 is highest priority)
        influential.sort(key=lambda x: (x.get('priority_level', 999), x.get('date_str', 'ZZZ')))

        return influential
