"""
Email notification system for weekly digests.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class EmailSender:
    """Sends email notifications about events."""

    def __init__(self, gmail_user: str, gmail_app_password: str, recipient: str):
        self.gmail_user = gmail_user
        self.gmail_app_password = gmail_app_password
        self.recipient = recipient

    def create_email_body(self, events: List[Dict]) -> str:
        """Creates formatted email body from events list."""

        if not events:
            return """
<html>
<body>
<h2>Boston/Cambridge AI Events - Weekly Digest</h2>
<p>No influential AI events found for this week.</p>
<p>The tracker will continue monitoring and will notify you when relevant events are discovered.</p>
</body>
</html>
"""

        # Group by priority level
        priority_1 = [e for e in events if e.get('priority_level') == 1]
        priority_2 = [e for e in events if e.get('priority_level') == 2]
        priority_3 = [e for e in events if e.get('priority_level') == 3]

        html = """
<html>
<head>
<style>
    body { font-family: Arial, sans-serif; }
    .event { margin-bottom: 25px; border-left: 4px solid #0066cc; padding-left: 15px; }
    .priority-1 { border-left-color: #cc0000; }
    .priority-2 { border-left-color: #ff6600; }
    .priority-3 { border-left-color: #0066cc; }
    .speaker-name { font-size: 18px; font-weight: bold; color: #000; }
    .event-date { font-size: 16px; font-weight: bold; color: #333; }
    .event-title { font-size: 14px; color: #444; margin-top: 5px; }
    .event-details { font-size: 13px; color: #666; margin-top: 5px; }
    .section-header { color: #cc0000; font-size: 20px; font-weight: bold; margin-top: 30px; margin-bottom: 15px; }
    h1 { color: #0066cc; }
</style>
</head>
<body>
<h1>🎯 Boston/Cambridge AI Events - Weekly Digest</h1>
<p><em>Generated on """ + datetime.now().strftime("%B %d, %Y at %I:%M %p EST") + """</em></p>
"""

        if priority_1:
            html += '<div class="section-header">🔴 TOP PRIORITY - Must Know</div>\n'
            html += '<p><em>These are speakers from your VIP list</em></p>\n'
            for event in priority_1:
                html += self._format_event(event, "priority-1")

        if priority_2:
            html += '<div class="section-header">🟠 HIGH PRIORITY - Very Influential</div>\n'
            html += '<p><em>Speakers with major positions/affiliations in AI field</em></p>\n'
            for event in priority_2:
                html += self._format_event(event, "priority-2")

        if priority_3:
            html += '<div class="section-header">🔵 NOTABLE - Relevant Organizations</div>\n'
            for event in priority_3:
                html += self._format_event(event, "priority-3")

        html += """
<hr style="margin-top: 40px;">
<p style="font-size: 12px; color: #999;">
This is an automated weekly digest of AI-related events in the Boston/Cambridge area.<br>
Tracking: MIT, Harvard, BU, BC, Tufts, and affiliated centers, bookstores, and conferences.
</p>
</body>
</html>
"""

        return html

    def _format_event(self, event: Dict, priority_class: str) -> str:
        """Formats a single event as HTML."""
        speakers_html = ""
        if event.get('speakers'):
            speakers_list = ', '.join(event['speakers'])
            speakers_html = f'<div class="speaker-name">👤 {speakers_list}</div>\n'

        date_str = event.get('date_str', 'Date TBD')

        event_html = f"""
<div class="event {priority_class}">
{speakers_html}    <div class="event-date">📅 {date_str}</div>
    <div class="event-title">{event.get('title', 'Untitled Event')}</div>
    <div class="event-details">
        📍 {event.get('location', 'Location TBD')} |
        🏛️ {event.get('source', 'Unknown Source')}
    </div>
"""

        if event.get('influence_reason'):
            event_html += f'    <div class="event-details">✨ {event["influence_reason"]}</div>\n'

        if event.get('url'):
            event_html += f'    <div class="event-details">🔗 <a href="{event["url"]}">{event["url"]}</a></div>\n'

        if event.get('description'):
            desc = event['description'][:300]
            if len(event['description']) > 300:
                desc += "..."
            event_html += f'    <div class="event-details">{desc}</div>\n'

        event_html += "</div>\n"

        return event_html

    def send_email(self, events: List[Dict]) -> bool:
        """Send email digest with events."""
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🎯 AI Events Digest - {datetime.now().strftime('%B %d, %Y')}"
            msg['From'] = self.gmail_user
            msg['To'] = self.recipient

            # Create HTML body
            html_body = self.create_email_body(events)
            html_part = MIMEText(html_body, 'html')
            msg.attach(html_part)

            # Send email
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                server.login(self.gmail_user, self.gmail_app_password)
                server.send_message(msg)

            logger.info(f"Email sent successfully to {self.recipient}")
            return True

        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False

    def send_test_email(self) -> bool:
        """Send a test email to verify configuration."""
        test_events = [
            {
                'speakers': ['Sam Altman'],
                'date_str': 'January 20, 2026',
                'title': 'The Future of AI and Society',
                'location': 'MIT Media Lab',
                'source': 'MIT Events',
                'url': 'https://example.com',
                'is_influential': True,
                'priority_level': 1,
                'influence_reason': 'Priority speaker: Sam Altman',
                'description': 'A discussion on the societal implications of artificial intelligence.',
            }
        ]

        return self.send_email(test_events)
