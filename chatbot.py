import json
import re
from pathlib import Path


FAQ_FILE = Path(__file__).with_name("faq_data.json")
FALLBACK_ANSWER = (
    "I’m sorry, I don’t know that one yet. Try asking in a different way, "
    "or contact the college office for help."
)


def _normalize(text):
    """Make text lowercase and turn punctuation into spaces for easy matching."""
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def get_faqs():
    """Read the FAQ list from the JSON file next to this Python file."""
    if not FAQ_FILE.exists():
        raise FileNotFoundError(f"{FAQ_FILE.name} was not found next to app.py.")

    with FAQ_FILE.open(encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict) or not isinstance(data.get("faqs"), list):
        raise ValueError("The JSON file must contain a top-level 'faqs' list.")

    required_fields = ("category", "questions", "keywords", "answer")
    for number, faq in enumerate(data["faqs"], start=1):
        if not isinstance(faq, dict) or any(field not in faq for field in required_fields):
            raise ValueError(f"FAQ number {number} is missing a required field.")
        if not isinstance(faq["questions"], list) or not isinstance(faq["keywords"], list):
            raise ValueError(f"FAQ number {number} needs question and keyword lists.")

    return data["faqs"]


def find_answer(question, faqs=None):
    """Return the closest FAQ answer using simple keyword and question matching."""
    if not question or not question.strip():
        return "Please type a question so I can try to help."

    if faqs is None:
        faqs = get_faqs()

    normalized_question = _normalize(question)
    question_words = set(normalized_question.split())
    best_faq = None
    best_score = 0

    for faq in faqs:
        score = 0

        # Longer keyword phrases are more specific, so they earn more points.
        for keyword in faq["keywords"]:
            normalized_keyword = _normalize(keyword)
            if normalized_keyword and f" {normalized_keyword} " in f" {normalized_question} ":
                score += len(normalized_keyword.split()) + 1

        # Also recognize the example questions stored for each FAQ.
        for example in faq["questions"]:
            example_words = set(_normalize(example).split())
            if example_words and example_words.issubset(question_words):
                score += 2
                break

        if score > best_score:
            best_faq = faq
            best_score = score

    # Ignore questions unless at least one keyword or example question matched.
    if best_faq is not None and best_score >= 2:
        return best_faq["answer"]

    return FALLBACK_ANSWER
