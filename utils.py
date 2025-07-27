import re
from difflib import get_close_matches

# Field alias dictionary for normalization
FIELD_ALIASES = {
    "make": {
        "vw": "volkswagen",
        "merc": "mercedes",
        "bwm": "bmw"
    },
    "drive_type": {
        "4wd": "four wheel drive",
        "awd": "all wheel drive",
        "fwd": "front wheel drive",
        "rwd": "rear wheel drive",
        "4x4": "four wheel drive"
    },
    "fuel_type": {
        "hybrid": "hybrid-petrol",
        "hybrid petrol": "hybrid-petrol",
        "petrol hybrid": "hybrid-petrol"
    },
    "badge": {
        "gts apollo": "gts apollo blue",
        "e d": "black edition"
    }
}

# Normalize text by lowercasing, removing symbols, and normalizing delimiters
def normalize(text):
    text = text.lower().replace("-", " ").replace("/", " ")
    return re.sub(r"[^\w\s]", " ", text).strip()

# Apply alias mapping if present
def apply_aliases(field, token):
    aliases = FIELD_ALIASES.get(field, {})
    return aliases.get(token, token)

# Generate n-grams of given token list
def get_ngrams(tokens, n):
    return [" ".join(tokens[i:i+n]) for i in range(len(tokens)-n+1)]

# Return closest string match from options using Levenshtein distance
def fuzzy_match(term, options, cutoff=0.85):
    matches = get_close_matches(term, options, n=1, cutoff=cutoff)
    return matches[0] if matches else None