import re


PORTFOLIO_TEMPLATE = """\
# {name}

Professional Summary
{summary}

Profession
{profession}

Experience
{experience}

Skills
{skills}

Contact
- Location: {location}
- Email: {email}
- Phone: {phone}
"""


def extract_experience(text: str) -> str:
    """
    Extract years of experience from spoken text.
    Example: '5 years', '10 year experience'
    """
    match = re.search(r'(\d+)\s*(year|years)', text.lower())
    if match:
        return f"{match.group(1)} years experience"
    return "Experience not clearly mentioned"


def detect_profession_and_skills(text: str):
    """
    Detect profession and skills based on keywords in speech.
    """

    text_lower = text.lower()

    # Tailoring
    if any(word in text_lower for word in ["tailor", "stitch", "blouse", "saree"]):
        return (
            "Tailoring Professional",
            "Stitching, Blouse Designing, Saree Stitching, Customer Handling",
        )

    # Farming
    if any(word in text_lower for word in ["farmer", "farming", "agriculture", "crop"]):
        return (
            "Farmer",
            "Crop Management, Field Work, Agricultural Practices",
        )

    # Cooking
    if any(word in text_lower for word in ["cook", "cooking", "chef"]):
        return (
            "Cook",
            "Food Preparation, Kitchen Management",
        )

    # Construction
    if any(word in text_lower for word in ["construction", "mason", "building"]):
        return (
            "Construction Worker",
            "Brick Work, Site Handling, Construction Skills",
        )

    # Driving
    if any(word in text_lower for word in ["driver", "driving"]):
        return (
            "Driver",
            "Vehicle Handling, Safe Driving",
        )

    # Default fallback
    return (
        "Skilled Worker",
        "Based on spoken experience",
    )


def generate_portfolio(spoken_text: str, *, name="User", location="Hyderabad", email="", phone="") -> str:
    """
    Generate portfolio strictly from spoken voice content.
    No hardcoded education, no tech defaults.
    """

    summary = spoken_text.strip() if spoken_text else "No spoken text detected."

    profession, skills = detect_profession_and_skills(spoken_text)

    experience = extract_experience(spoken_text)

    return PORTFOLIO_TEMPLATE.format(
        name=name,
        summary=summary,
        profession=profession,
        experience=experience,
        skills=skills,
        location=location,
        email=email or "Not provided",
        phone=phone or "Not provided",
    )