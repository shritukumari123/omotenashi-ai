import json

_faqs = None

def load_faqs():
    global _faqs
    if _faqs is not None:
        return
    with open("data/faq_japanese.json", "r",
               encoding="utf-8") as f:
        _faqs = json.load(f)
    print(f"Loaded {len(_faqs)} FAQ entries.")

def search_faq(query: str, n=2) -> str:
    load_faqs()
    query_lower = query.lower()
    matched = []

    for faq in _faqs:
        q = faq["question"].lower()
        # Simple keyword matching
        keywords = query_lower.split()
        matches = sum(1 for k in keywords if k in q
                      or k in faq["answer"].lower())
        if matches > 0:
            matched.append((matches, faq["answer"]))

    # Sort by most matches first
    matched.sort(key=lambda x: x[0], reverse=True)
    top = [a for _, a in matched[:n]]

    # If no keyword match, return first 2 FAQs as fallback
    if not top:
        top = [f["answer"] for f in _faqs[:n]]

    return "\n".join(top)