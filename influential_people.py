"""
List of influential people in AI, policy, safety, ethics, and governance.
This list is used to identify high-priority events.
"""

# Core list of high-priority people (from user's list)
PRIORITY_SPEAKERS = [
    # Tech Company Leaders
    "Marc Andreessen",
    "Sam Altman",
    "Demis Hassabis",
    "Mustafa Suleyman",
    "Fei-Fei Li",
    "Alexandr Wang",
    "Eric Schmidt",
    "Yann LeCun",

    # AI Safety & Research
    "Paul Christiano",
    "Holden Karnofsky",
    "Ajeya Cotra",
    "Yoshua Bengio",
    "Daniel Kokotajlo",
    "Stuart Russell",
    "Dan Hendrycks",
    "Joe Carlsmith",
    "Leopold Aschenbrenner",

    # AI Ethics & Policy
    "Arvind Narayanan",
    "Emily Bender",
    "Timnit Gebru",
    "Karen Hao",
    "Meredith Whittaker",
    "Amba Kak",
    "Helen Toner",
    "Jade Leung",
    "Jack Clark",
    "Miles Brundage",

    # Policy & Governance
    "Jason Crawford",
    "Dean Ball",
    "Michael Kratsios",
    "Dario Amodei",
    "Dwarkesh Patel",

    # Politicians
    "Josh Hawley",
    "Alex Padilla",
    "Ted Cruz",

    # Other Influential Figures
    "Will MacAskill",
    "Vitalik Buterin",
    "Seb Krier",
    "Kim Zemblin",
    "Saffron Huang",
]

# Additional keywords/titles that indicate influential speakers
INFLUENTIAL_INDICATORS = [
    # Company positions
    "CEO", "CTO", "Chief", "President", "Founder", "Co-founder",
    "Director", "Head of",

    # Companies
    "OpenAI", "Anthropic", "Google DeepMind", "DeepMind", "Meta AI",
    "Microsoft Research", "Google Brain", "Apple", "Amazon",
    "Stability AI", "Midjourney", "Character.AI", "Cohere",
    "Hugging Face", "Scale AI",

    # Government/Policy
    "Senator", "Representative", "Congressman", "Congresswoman",
    "Secretary", "White House", "Deputy", "Assistant Secretary",
    "Commissioner", "Chair", "FTC", "FCC", "NIST", "OSTP",

    # Think Tanks & Organizations
    "RAND", "Brookings", "Council on Foreign Relations", "CFR",
    "Center for Security and Emerging Technology", "CSET",
    "Future of Humanity Institute", "FHI", "Center for AI Safety",
    "Partnership on AI", "AI Now Institute", "Data & Society",
    "Electronic Frontier Foundation", "EFF", "Access Now",
    "Future of Life Institute", "Open Philanthropy",

    # Academic (but senior/notable)
    "Dean", "Provost", "Chancellor", "Nobel", "Turing Award",
    "MacArthur Fellow", "Rhodes Scholar",
]

# Organizations to track
RELEVANT_ORGANIZATIONS = [
    "Anthropic",
    "OpenAI",
    "Google DeepMind",
    "Meta AI",
    "Microsoft Research",
    "Stability AI",
    "Scale AI",
    "Hugging Face",
    "Center for AI Safety",
    "AI Now Institute",
    "Partnership on AI",
    "Future of Life Institute",
    "Open Philanthropy",
    "Effective Altruism",
    "CSET",
    "Berkman Klein Center",
]

def is_influential_speaker(speaker_name, title="", organization="", description=""):
    """
    Determines if a speaker is influential based on name, title, and context.

    Args:
        speaker_name: Name of the speaker
        title: Speaker's title/position
        organization: Speaker's organization/affiliation
        description: Event or speaker description

    Returns:
        tuple: (is_influential: bool, priority_level: int, reason: str)
               priority_level: 1 (highest - on priority list), 2 (indicators match), 3 (relevant org)
    """
    combined_text = f"{speaker_name} {title} {organization} {description}".lower()

    # Check if speaker is on priority list
    for priority_speaker in PRIORITY_SPEAKERS:
        if priority_speaker.lower() in speaker_name.lower():
            return (True, 1, f"Priority speaker: {priority_speaker}")

    # Check for influential indicators
    for indicator in INFLUENTIAL_INDICATORS:
        if indicator.lower() in combined_text:
            return (True, 2, f"Influential indicator: {indicator}")

    # Check for relevant organizations
    for org in RELEVANT_ORGANIZATIONS:
        if org.lower() in combined_text:
            return (True, 3, f"Relevant organization: {org}")

    return (False, 0, "")

def get_priority_speakers_variations():
    """Returns variations of priority speaker names for better matching."""
    variations = set()
    for name in PRIORITY_SPEAKERS:
        variations.add(name.lower())
        # Add last name only for better matching
        parts = name.split()
        if len(parts) >= 2:
            variations.add(parts[-1].lower())
    return variations
