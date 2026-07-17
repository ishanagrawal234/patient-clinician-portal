"""
Classifier: urgency detection and specialty mapping.

Urgency detection uses a hybrid approach:
    1. Keyword scan (fast, catches obvious cases)
    2. LLM fallback (for borderline cases)

Specialty detection uses keyword-to-specialty mapping.
"""

import logging
import re

from apps.core.constants import UrgencyLevel

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Urgency Keywords
# ---------------------------------------------------------------------------

# Keywords mapped to urgency levels, ordered from most to least severe.
# Each entry is (urgency_level, [list of keyword patterns]).
# Patterns are matched case-insensitively against the full question text.

URGENCY_KEYWORDS = {
    UrgencyLevel.CRITICAL: [
        r'\bchest\s+pain\b',
        r'\bheart\s+attack\b',
        r'\bstroke\b',
        r'\bcan\'?t\s+breathe\b',
        r'\bcannot\s+breathe\b',
        r'\bdifficulty\s+breathing\b',
        r'\bsevere\s+bleeding\b',
        r'\bunconscious\b',
        r'\bfainted\b',
        r'\bseizure\b',
        r'\bsuicid',  # suicide, suicidal
        r'\bself[\s-]?harm\b',
        r'\boverdose\b',
        r'\banaphyla',  # anaphylaxis, anaphylactic
        r'\bsevere\s+allergic\b',
        r'\bchok(e|ing)\b',
        r'\bnot\s+breathing\b',
        r'\bcardiac\s+arrest\b',
        r'\bblood\s+clot\b',
        r'\bparalysis\b',
        r'\bparalyzed\b',
    ],
    UrgencyLevel.HIGH: [
        r'\bhigh\s+fever\b',
        r'\bfever.*\b10[2-9]\b',  # fever 102+
        r'\bsevere\s+pain\b',
        r'\bvomiting\s+blood\b',
        r'\bblood\s+in\s+(stool|urine)\b',
        r'\bshortness\s+of\s+breath\b',
        r'\bhead\s+injury\b',
        r'\bconcussion\b',
        r'\bfracture\b',
        r'\bbroken\s+bone\b',
        r'\bsevere\s+headache\b',
        r'\bworst\s+headache\b',
        r'\bbloody\s+stool\b',
        r'\bdiabetic\b.*\bemergency\b',
        r'\bextreme\s+dizziness\b',
        r'\bfainting\b',
        r'\bsevere\s+burn\b',
        r'\bsevere\s+swelling\b',
    ],
    UrgencyLevel.MEDIUM: [
        r'\bfever\b',
        r'\bpersistent\b',
        r'\brecurring\b',
        r'\binfection\b',
        r'\bswelling\b',
        r'\bmoderate\s+pain\b',
        r'\brash\b',
        r'\bitch(y|ing)\b',
        r'\bsore\s+throat\b',
        r'\bcough(ing)?\b',
        r'\bvomit(ing)?\b',
        r'\bnausea\b',
        r'\bdiarrhea\b',
        r'\bdizz(y|iness)\b',
        r'\bnumb(ness)?\b',
        r'\bpainful\b',
        r'\bburning\b',
        r'\bswollen\b',
        r'\bbruise\b',
        r'\bbleed(ing)?\b',
    ],
    # Everything else defaults to LOW — no keywords needed
}


def classify_urgency(question):
    """
    Classify the urgency level of a patient's question.

    Hybrid approach:
        1. Scan for keywords (fast, deterministic)
        2. If no strong match, use LLM fallback

    Args:
        question: The patient's question text.

    Returns:
        str: One of the UrgencyLevel values ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')
    """
    question_lower = question.lower()

    # Check from most severe to least severe
    for level in [UrgencyLevel.CRITICAL, UrgencyLevel.HIGH, UrgencyLevel.MEDIUM]:
        patterns = URGENCY_KEYWORDS[level]
        for pattern in patterns:
            if re.search(pattern, question_lower):
                logger.info(
                    f'Urgency classified as {level} via keyword match '
                    f'(pattern: {pattern})'
                )
                return level

    # No keyword matched — use LLM fallback for borderline cases
    # Only import here to avoid circular imports and unnecessary model loading
    try:
        from apps.chatbot.rag.generator import generate_urgency_classification
        llm_result = generate_urgency_classification(question)
        logger.info(f'Urgency classified as {llm_result} via LLM fallback')
        return llm_result
    except Exception as e:
        logger.warning(f'LLM urgency fallback failed: {e}, defaulting to LOW')
        return UrgencyLevel.LOW


# ---------------------------------------------------------------------------
# Specialty Keyword Mapping
# ---------------------------------------------------------------------------

# Maps keyword patterns to specialty names (must match Specialty.name in DB).
# Each tuple is (specialty_name, [list of keyword patterns]).
# Checked in order; first match wins.

SPECIALTY_KEYWORDS = [
    ('Cardiology', [
        r'\bheart\b', r'\bcardiac\b', r'\bchest\s+pain\b', r'\bblood\s+pressure\b',
        r'\bhypertension\b', r'\bcholesterol\b', r'\barrhythmia\b', r'\bpalpitation\b',
        r'\bcardiovascular\b',
    ]),
    ('Dermatology', [
        r'\bskin\b', r'\brash\b', r'\bacne\b', r'\bitch(y|ing)?\b', r'\beczema\b',
        r'\bpsoriasis\b', r'\bmole\b', r'\bwart\b', r'\bdermatitis\b', r'\bhives\b',
        r'\bfungal\b', r'\bring\s*worm\b',
    ]),
    ('Orthopedics', [
        r'\bbone\b', r'\bjoint\b', r'\bfracture\b', r'\bsprain\b', r'\bback\s+pain\b',
        r'\barthritis\b', r'\bknee\b', r'\bshoulder\b', r'\bspine\b', r'\bscoliosis\b',
        r'\bligament\b', r'\btendon\b', r'\bmusculoskeletal\b',
    ]),
    ('Neurology', [
        r'\bbrain\b', r'\bheadache\b', r'\bmigraine\b', r'\bseizure\b', r'\bepilepsy\b',
        r'\bnerve\b', r'\bneuropathy\b', r'\bstroke\b', r'\btremor\b', r'\bparkinson\b',
        r'\bmemory\s+loss\b', r'\bvertigo\b', r'\bneurological\b',
    ]),
    ('Pediatrics', [
        r'\bchild\b', r'\bbaby\b', r'\binfant\b', r'\bnewborn\b', r'\bpediatric\b',
        r'\btoddler\b', r'\bvaccin', r'\bimmunization\b',
    ]),
    ('Psychiatry', [
        r'\bdepression\b', r'\banxiety\b', r'\bmental\s+health\b', r'\binsomnia\b',
        r'\bstress\b', r'\bbipolar\b', r'\bschizophrenia\b', r'\bptsd\b',
        r'\bpanic\s+attack\b', r'\bself[\s-]?harm\b', r'\bsuicid',
    ]),
    ('Gastroenterology', [
        r'\bstomach\b', r'\bdigest', r'\babdominal\b', r'\bnausea\b', r'\bvomit',
        r'\bdiarrhea\b', r'\bconstipation\b', r'\bacid\s+reflux\b', r'\bibs\b',
        r'\bliver\b', r'\bgastritis\b', r'\bulcer\b', r'\bgallbladder\b',
    ]),
    ('Pulmonology', [
        r'\blung\b', r'\basthma\b', r'\bbronchitis\b', r'\bpneumonia\b',
        r'\bcough(ing)?\b', r'\bbreathing\b', r'\brespiratory\b', r'\bcopd\b',
        r'\bwheezing\b', r'\btuberculosis\b',
    ]),
    ('Endocrinology', [
        r'\bdiabet', r'\bthyroid\b', r'\bhormone\b', r'\binsulin\b',
        r'\bmetaboli', r'\bpcos\b', r'\badrenal\b', r'\bpituitary\b',
    ]),
    ('Ophthalmology', [
        r'\beye\b', r'\bvision\b', r'\bblurr(y|ed)\b', r'\bcataract\b',
        r'\bglaucoma\b', r'\bretina\b', r'\bconjunctivitis\b', r'\bpink\s+eye\b',
    ]),
    ('ENT', [
        r'\bear\b', r'\bnose\b', r'\bthroat\b', r'\bsinus\b', r'\btonsil\b',
        r'\bhearing\b', r'\btinnitus\b', r'\bnasal\b', r'\bsnoring\b',
    ]),
    ('Gynecology', [
        r'\bmenstrua', r'\bperiod\b', r'\bpregnancy\b', r'\bpregnant\b',
        r'\bovary\b', r'\buterus\b', r'\bcervical\b', r'\bpap\s+smear\b',
        r'\bcontracepti', r'\bmenopause\b',
    ]),
    ('Urology', [
        r'\bkidney\b', r'\burinary\b', r'\bbladder\b', r'\bprostate\b',
        r'\buti\b', r'\burin(e|ation)\b', r'\bkidney\s+stone\b',
    ]),
    ('Oncology', [
        r'\bcancer\b', r'\btumor\b', r'\bchemo', r'\bradiation\s+therapy\b',
        r'\bleukemia\b', r'\blymphoma\b', r'\bmalignant\b', r'\bbiopsy\b',
    ]),
    ('General Medicine', [
        r'\bfever\b', r'\bcold\b', r'\bflu\b', r'\bfatigue\b', r'\bweakness\b',
        r'\bweight\b', r'\bdiet\b', r'\bnutrition\b', r'\bvitamin\b',
    ]),
]


def detect_specialty(question):
    """
    Detect the most likely medical specialty for a patient's question
    using keyword matching.

    Args:
        question: The patient's question text.

    Returns:
        str or None: The specialty name (matching Specialty.name in DB),
                     or None if no match is found.
    """
    question_lower = question.lower()

    for specialty_name, patterns in SPECIALTY_KEYWORDS:
        for pattern in patterns:
            if re.search(pattern, question_lower):
                logger.info(
                    f'Specialty detected: {specialty_name} '
                    f'(pattern: {pattern})'
                )
                return specialty_name

    logger.info('No specialty detected from keywords, defaulting to None')
    return None
