from utils import normalize, apply_aliases, get_ngrams, fuzzy_match


# ------------------------------------------
# VEHICLE DESCRIPTION MATCHING ALGORITHM
# ------------------------------------------
# Given a text description of a vehicle, this script:
# 1. Normalizes the text and breaks it into n-grams (1–3 tokens).
# 2. Applies field-specific aliases to match variants (e.g., 'vw' -> 'volkswagen').
# 3. Compares the extracted values against known database fields (make, model, etc.).
# 4. Uses exact and fuzzy matching to extract field-level attributes.
# 5. Scores each vehicle in the DB for matching strength.
# 6. Selects the vehicle with the highest score (preferring higher listing counts as tiebreaker).
# 7. Outputs vehicle ID and a confidence score (0–10).
# ------------------------------------------

# Extract features using lookup dictionary from DB
def extract_keywords(desc, lookup):
    raw = normalize(desc)
    tokens = raw.split()
    attributes = {key: None for key in lookup}

    for key in lookup:
        # Try trigram, bigram, then unigrams
        ngrams = get_ngrams(tokens, 3) + get_ngrams(tokens, 2) + tokens
        ngrams = [apply_aliases(key, n) for n in ngrams]

        for phrase in ngrams:
            if phrase in lookup[key]:
                attributes[key] = phrase
                break

        if not attributes[key]:
            for phrase in ngrams:
                match = fuzzy_match(phrase, lookup[key])
                if match:
                    attributes[key] = match
                    break

    return attributes

# Compute score between extracted fields and database row
def score_match(vehicle, extracted):
    score = 0
    matched_fields = []

    for field in ["make", "model", "badge", "transmission_type", "fuel_type", "drive_type"]:
        v = normalize(vehicle.get(field) or "")
        e = normalize(extracted.get(field) or "")
        if v and e and v == e:
            matched_fields.append(field)
            score += 2 if field in ["make", "model", "badge"] else 1

    # Bonus if all core identifiers matched
    if all(f in matched_fields for f in ["make", "model", "badge"]):
        score += 1

    return min(score, 10)