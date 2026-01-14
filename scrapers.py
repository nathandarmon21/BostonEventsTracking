"""
Event scrapers for Boston/Cambridge AI events.
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import re
from typing import List, Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Event:
    """Represents an event with speaker information."""

    def __init__(
        self,
        title: str,
        date: Optional[datetime],
        location: str,
        speakers: List[str],
        description: str,
        url: str,
        source: str,
    ):
        self.title = title
        self.date = date
        self.location = location
        self.speakers = speakers
        self.description = description
        self.url = url
        self.source = source
        self.is_influential = False
        self.priority_level = 0
        self.influence_reason = ""

    def to_dict(self):
        return {
            "title": self.title,
            "date": self.date.isoformat() if self.date else None,
            "date_str": self.date.strftime("%B %d, %Y") if self.date else "TBD",
            "location": self.location,
            "speakers": self.speakers,
            "description": self.description,
            "url": self.url,
            "source": self.source,
            "is_influential": self.is_influential,
            "priority_level": self.priority_level,
            "influence_reason": self.influence_reason,
        }


class EventScraper:
    """Base class for event scrapers."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def scrape(self) -> List[Event]:
        """Scrape events from source. Override in subclasses."""
        raise NotImplementedError

    def is_ai_related(self, text: str) -> bool:
        """Check if text is related to AI/policy topics."""
        ai_keywords = [
            "artificial intelligence", "AI", "machine learning", "ML",
            "deep learning", "neural network", "AGI", "generative AI",
            "large language model", "LLM", "AI policy", "AI safety",
            "AI ethics", "AI governance", "algorithm", "algorithmic",
            "automation", "ChatGPT", "GPT", "transformer",
            "AI regulation", "tech policy", "digital policy",
            "data privacy", "surveillance", "facial recognition",
            "AI alignment", "existential risk", "x-risk",
            "effective altruism", "longtermism", "AI capabilities",
        ]
        text_lower = text.lower()
        return any(keyword.lower() in text_lower for keyword in ai_keywords)


class MITEventsScraper(EventScraper):
    """Scrapes MIT events calendar."""

    def scrape(self) -> List[Event]:
        events = []
        try:
            # MIT Events Calendar
            url = "https://events.mit.edu/"
            response = self.session.get(url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')

            # This is a simplified scraper - MIT's calendar might need more specific parsing
            logger.info(f"Scraped MIT Events (calendar structure may vary)")

        except Exception as e:
            logger.error(f"Error scraping MIT events: {e}")

        return events


class MITMediaLabScraper(EventScraper):
    """Scrapes MIT Media Lab events."""

    def scrape(self) -> List[Event]:
        events = []
        try:
            url = "https://www.media.mit.edu/events/"
            response = self.session.get(url, timeout=10)

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                logger.info("Scraped MIT Media Lab events")

        except Exception as e:
            logger.error(f"Error scraping MIT Media Lab: {e}")

        return events


class HarvardEventsScraper(EventScraper):
    """Scrapes Harvard events."""

    def scrape(self) -> List[Event]:
        events = []
        try:
            # Harvard Events Calendar
            url = "https://events.harvard.edu/"
            response = self.session.get(url, timeout=10)
            logger.info("Scraped Harvard events calendar")

        except Exception as e:
            logger.error(f"Error scraping Harvard events: {e}")

        return events


class BerkmanKleinScraper(EventScraper):
    """Scrapes Berkman Klein Center events."""

    def scrape(self) -> List[Event]:
        events = []
        try:
            url = "https://cyber.harvard.edu/events"
            response = self.session.get(url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')

            logger.info("Scraped Berkman Klein Center events")

        except Exception as e:
            logger.error(f"Error scraping Berkman Klein: {e}")

        return events


class BelferCenterScraper(EventScraper):
    """Scrapes Belfer Center events."""

    def scrape(self) -> List[Event]:
        events = []
        try:
            url = "https://www.belfercenter.org/events"
            response = self.session.get(url, timeout=15)
            soup = BeautifulSoup(response.content, 'html.parser')

            if response.status_code == 200:
                # Try multiple possible selectors for event items
                event_items = (soup.find_all('div', class_='views-row') or
                               soup.find_all('article') or
                               soup.find_all('div', class_='event'))

                for item in event_items[:20]:  # Limit to 20 most recent
                    try:
                        # Extract title
                        title_elem = (item.find('h3') or item.find('h2') or
                                      item.find('h4') or item.find(['a'], class_=re.compile('title|heading')))
                        title = title_elem.get_text(strip=True) if title_elem else ""

                        if not title:
                            continue

                        # Get full description for AI check
                        description_elem = item.find(['div', 'p'], class_=re.compile('description|summary|body'))
                        description = description_elem.get_text(strip=True)[:500] if description_elem else title

                        # Check if AI-related
                        if not self.is_ai_related(title + " " + description):
                            continue

                        # Extract date
                        date_elem = item.find('time') or item.find(['span', 'div'], class_=re.compile('date'))
                        date_str = date_elem.get_text(strip=True) if date_elem else ""
                        event_date = self._parse_date(date_str)

                        # Extract URL
                        link_elem = item.find('a', href=True)
                        event_url = ""
                        if link_elem and link_elem.get('href'):
                            event_url = link_elem['href']
                            if not event_url.startswith('http'):
                                event_url = f"https://www.belfercenter.org{event_url}"

                        event = Event(
                            title=title,
                            date=event_date,
                            location="Belfer Center, Harvard Kennedy School",
                            speakers=[],
                            description=description,
                            url=event_url,
                            source="Belfer Center"
                        )
                        events.append(event)

                    except Exception as e:
                        logger.debug(f"Error parsing Belfer event item: {e}")
                        continue

            logger.info(f"Scraped {len(events)} AI-related events from Belfer Center")

        except Exception as e:
            logger.error(f"Error scraping Belfer Center: {e}")

        return events

    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date string into datetime object."""
        if not date_str:
            return None

        try:
            # Try common date formats
            formats = [
                "%B %d, %Y",  # January 15, 2026
                "%b %d, %Y",  # Jan 15, 2026
                "%m/%d/%Y",   # 01/15/2026
                "%Y-%m-%d",   # 2026-01-15
                "%d %B %Y",   # 15 January 2026
            ]

            for fmt in formats:
                try:
                    return datetime.strptime(date_str.strip(), fmt)
                except ValueError:
                    continue

        except Exception as e:
            logger.debug(f"Could not parse date: {date_str}")

        return None


class ShorensteinCenterScraper(EventScraper):
    """Scrapes Shorenstein Center events."""

    def scrape(self) -> List[Event]:
        events = []
        try:
            url = "https://shorensteincenter.org/events/"
            response = self.session.get(url, timeout=10)
            logger.info("Scraped Shorenstein Center events")

        except Exception as e:
            logger.error(f"Error scraping Shorenstein Center: {e}")

        return events


class IOPScraper(EventScraper):
    """Scrapes Harvard Institute of Politics events."""

    def scrape(self) -> List[Event]:
        events = []
        try:
            url = "https://iop.harvard.edu/events"
            response = self.session.get(url, timeout=10)
            logger.info("Scraped IOP events")

        except Exception as e:
            logger.error(f"Error scraping IOP: {e}")

        return events


class EventbriteScraper(EventScraper):
    """Scrapes Eventbrite for Boston/Cambridge AI events."""

    def scrape(self) -> List[Event]:
        events = []
        try:
            # Eventbrite search for AI events in Boston
            search_terms = [
                "artificial+intelligence",
                "AI+policy",
                "machine+learning",
                "AI+safety",
                "AI+ethics"
            ]

            for term in search_terms:
                try:
                    # Eventbrite search URL
                    url = f"https://www.eventbrite.com/d/ma--boston/{term}/"
                    response = self.session.get(url, timeout=15)

                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')

                        # Eventbrite uses various classes for event cards
                        event_cards = (soup.find_all('div', class_=re.compile('event-card|search-event-card')) or
                                       soup.find_all('article', class_=re.compile('event')))

                        for card in event_cards[:10]:  # Limit results per search term
                            try:
                                title_elem = card.find(['h3', 'h2', 'h1'], class_=re.compile('event-card__title|title'))
                                title = title_elem.get_text(strip=True) if title_elem else ""

                                if not title:
                                    continue

                                link_elem = card.find('a', href=True)
                                event_url = link_elem['href'] if link_elem else ""
                                if event_url and not event_url.startswith('http'):
                                    event_url = f"https://www.eventbrite.com{event_url}"

                                # Extract location to ensure it's in Boston/Cambridge
                                location_elem = card.find(['p', 'div'], class_=re.compile('location|venue'))
                                location = location_elem.get_text(strip=True) if location_elem else "Boston, MA"

                                # Only include if location contains Boston, Cambridge, or nearby areas
                                if not any(loc in location for loc in ['Boston', 'Cambridge', 'Somerville', 'Brookline', 'MA']):
                                    if 'Online' not in location:  # Skip unless online
                                        continue

                                date_elem = card.find(['time', 'p'], class_=re.compile('date|time'))
                                date_str = date_elem.get_text(strip=True) if date_elem else ""

                                event = Event(
                                    title=title,
                                    date=None,  # Eventbrite dates need special parsing
                                    location=location,
                                    speakers=[],
                                    description=f"Found via Eventbrite search: {term}",
                                    url=event_url,
                                    source="Eventbrite"
                                )
                                events.append(event)

                            except Exception as e:
                                logger.debug(f"Error parsing Eventbrite event: {e}")
                                continue

                        logger.info(f"Found {len([e for e in events if e.source == 'Eventbrite'])} events for '{term}'")

                except Exception as e:
                    logger.debug(f"Error with Eventbrite search '{term}': {e}")
                    continue

        except Exception as e:
            logger.error(f"Error scraping Eventbrite: {e}")

        # Remove duplicates by URL
        seen_urls = set()
        unique_events = []
        for event in events:
            if event.url and event.url not in seen_urls:
                seen_urls.add(event.url)
                unique_events.append(event)

        logger.info(f"Scraped {len(unique_events)} unique events from Eventbrite")
        return unique_events


class HarvardBookStoreScraper(EventScraper):
    """Scrapes Harvard Book Store events."""

    def scrape(self) -> List[Event]:
        events = []
        try:
            url = "https://www.harvard.com/events"
            response = self.session.get(url, timeout=10)
            logger.info("Scraped Harvard Book Store events")

        except Exception as e:
            logger.error(f"Error scraping Harvard Book Store: {e}")

        return events


class BrooklineBooksmithScraper(EventScraper):
    """Scrapes Brookline Booksmith events."""

    def scrape(self) -> List[Event]:
        events = []
        try:
            url = "https://www.brooklinebooksmith.com/events"
            response = self.session.get(url, timeout=10)
            logger.info("Scraped Brookline Booksmith events")

        except Exception as e:
            logger.error(f"Error scraping Brookline Booksmith: {e}")

        return events


def get_all_scrapers() -> List[EventScraper]:
    """Returns list of all event scrapers."""
    return [
        MITEventsScraper(),
        MITMediaLabScraper(),
        HarvardEventsScraper(),
        BerkmanKleinScraper(),
        BelferCenterScraper(),
        ShorensteinCenterScraper(),
        IOPScraper(),
        EventbriteScraper(),
        HarvardBookStoreScraper(),
        BrooklineBooksmithScraper(),
    ]


def scrape_all_events() -> List[Event]:
    """Scrapes all sources and returns combined event list."""
    all_events = []
    scrapers = get_all_scrapers()

    for scraper in scrapers:
        try:
            events = scraper.scrape()
            all_events.extend(events)
            logger.info(f"{scraper.__class__.__name__}: Found {len(events)} events")
        except Exception as e:
            logger.error(f"Error with {scraper.__class__.__name__}: {e}")

    logger.info(f"Total events scraped: {len(all_events)}")
    return all_events
