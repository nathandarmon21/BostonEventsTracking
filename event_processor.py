"""
Event processing and speaker identification.
"""

import re
from typing import List
from scrapers import Event
from influential_people import is_influential_speaker, PRIORITY_SPEAKERS
import logging

logger = logging.getLogger(__name__)


class EventProcessor:
    """Processes events to identify influential speakers."""

    def __init__(self):
        self.priority_speakers_lower = [name.lower() for name in PRIORITY_SPEAKERS]

    def extract_speakers_from_text(self, text: str) -> List[str]:
        """
        Extract potential speaker names from text using patterns.

        Looks for patterns like:
        - "featuring [Name]"
        - "with [Name]"
        - "Speaker: [Name]"
        - "[Name], CEO of..."
        """
        speakers = []

        # Common patterns for speaker mentions
        patterns = [
            r'(?:speaker|featuring|with|presented by|moderator):\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            r'(?:featuring|with)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+),\s+(?:CEO|CTO|Chief|Director|Professor|Dr\.|President|Founder)',
            r'Dr\.\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            r'Professor\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, text)
            speakers.extend(matches)

        # Also check for priority speakers directly (case-insensitive)
        text_lower = text.lower()
        for priority_speaker in PRIORITY_SPEAKERS:
            if priority_speaker.lower() in text_lower:
                speakers.append(priority_speaker)

        # Remove duplicates while preserving order
        seen = set()
        unique_speakers = []
        for speaker in speakers:
            speaker_clean = speaker.strip()
            if speaker_clean and speaker_clean not in seen:
                seen.add(speaker_clean)
                unique_speakers.append(speaker_clean)

        return unique_speakers

    def process_event(self, event: Event) -> Event:
        """
        Process an event to extract and identify influential speakers.
        Updates the event object with speaker information and influence ratings.
        """
        # Combine text for speaker extraction
        full_text = f"{event.title} {event.description}"

        # Extract speakers if not already provided
        if not event.speakers:
            event.speakers = self.extract_speakers_from_text(full_text)

        # Check each speaker for influence
        is_influential = False
        highest_priority = 999
        best_reason = ""

        # Check event-level influence (even without specific speakers)
        event_influential, event_priority, event_reason = is_influential_speaker(
            speaker_name="",
            title="",
            organization=event.location,
            description=full_text
        )

        if event_influential:
            is_influential = True
            if event_priority < highest_priority:
                highest_priority = event_priority
                best_reason = event_reason

        # Check each speaker
        for speaker in event.speakers:
            speaker_influential, speaker_priority, speaker_reason = is_influential_speaker(
                speaker_name=speaker,
                title="",
                organization=event.location,
                description=full_text
            )

            if speaker_influential:
                is_influential = True
                if speaker_priority < highest_priority:
                    highest_priority = speaker_priority
                    best_reason = f"{speaker}: {speaker_reason}"

        # Update event
        event.is_influential = is_influential
        event.priority_level = highest_priority if is_influential else 0
        event.influence_reason = best_reason

        return event

    def process_events(self, events: List[Event]) -> List[Event]:
        """Process a list of events."""
        processed = []
        for event in events:
            try:
                processed_event = self.process_event(event)
                processed.append(processed_event)
            except Exception as e:
                logger.error(f"Error processing event: {e}")
                processed.append(event)  # Add unprocessed if error occurs

        # Log statistics
        influential_count = sum(1 for e in processed if e.is_influential)
        logger.info(f"Processed {len(processed)} events, {influential_count} influential")

        return processed

    def filter_influential(self, events: List[Event]) -> List[Event]:
        """Filter to only influential events and sort by priority."""
        influential = [e for e in events if e.is_influential]

        # Sort by priority level (1 is highest), then by date
        influential.sort(key=lambda x: (
            x.priority_level,
            x.date if x.date else "9999-12-31"
        ))

        return influential
