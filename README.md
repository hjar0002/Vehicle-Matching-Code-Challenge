# 🚗 Vehicle Description Matcher

This project implements a rule-based algorithm to match **free-text vehicle descriptions** (like you'd find on car marketplaces) to structured `vehicle` records stored in a relational database. Each match includes a **Vehicle ID** and a **confidence score (0–10)**.

It is built to solve real-world ambiguity in car listings — where users often provide partial, misspelled, or shorthand descriptions — using layered normalization, alias resolution, and both exact and fuzzy matching.

---

## 📂 Project Layout

```
├── data.sql               # SQL schema and seed data for vehicle & listing tables
├── db.py                  # Database utility: fetch lookup values, row-to-dict
├── inputs.txt             # Free-text input descriptions to match
├── logger.py              # Optional logging helper (not required to run)
├── main.py                # Entry point: parses args, performs matching
├── matcher.py             # Core logic: normalization, n-grams, field extraction, scoring
├── README.md              # Documentation explaining algorithm and design
├── READMEE-Requirements.md# Extra notes or breakdown (can be renamed/merged)
├── setup_db.py            # Script to initialize the SQLite DB using data.sql
├── utils.py               # Helpers for normalization, n-grams, fuzzy matching
├── vehicles.db            # SQLite database with preloaded tables and data
```

---

## 🧠 How the Algorithm Works — with Rationale

This problem is fundamentally about **interpreting unstructured natural language** and aligning it with **structured data**. That’s tricky, because:

- Descriptions are messy (typos, abbreviations, missing attributes)
- Real input: `VW Amarok Ultimate`, `Klugger AWD`, `RAV4 GX 4x4`
- Database values are structured and clean: `make`, `model`, `badge`, etc.

We designed a transparent, extensible algorithm with a layered approach:

### 1. Normalize Input

Lowercase everything, replace slashes/hyphens with spaces, strip punctuation. This reduces variability like:

```
"Toyota Kluger Black E/d 4WD" → "toyota kluger black e d 4wd"
```

Normalization is the first line of defense.

#### Why?

Because "4WD" should match "4wd" or "four-wheel-drive" or even "4WD/". This step ensures we’re working with a clean, uniform format before doing any matching.
### 2. Generate N-Grams (1, 2, 3 tokens)

This allows us to extract multi-word phrases like `"gts apollo"`, `"110tsi comfortline"`:

```python
["110tsi", "comfortline", "petrol"] →
    3-grams: "110tsi comfortline petrol"
    2-grams: "110tsi comfortline", "comfortline petrol"
    1-grams: "110tsi", "comfortline", "petrol"
```

This helps us catch real variant names without complex NLP.

#### Why
Why not just tokenize the string into individual words? Because important fields like badges or trim names span multiple words.

For example:
	•	"110TSI Comfortline" is the full badge
	•	"gts apollo" should match "gts apollo blue"

By generating:
	•	3-grams → for long, specific matches
	•	2-grams → common compound fields
	•	1-grams → fallback match

We increase our chances of catching meaningful field phrases in the correct order — without doing full syntactic parsing.

### 3. Apply Field-Specific Aliases

Here’s the thing: people don’t use canonical names. They say "vw" not "volkswagen", or "merc" for "mercedes". You can’t rely on the description using the same terms as the database.

So for each field (like make or drive_type), we maintain a dictionary of aliases → canonical form. For example:

```python
"4wd" → "four wheel drive"
"gts apollo" → "gts apollo blue"
```
#### Why
Why do this per-field instead of globally? Because the same phrase might mean different things depending on context (e.g., "rwd" should only map in drive_type).

This alias mapping layer gives us:
	•	Clear control over common variations
	•	Fast exact matching
	•	Extensibility (we can later externalize this into a YAML)


### 4. Exact Match First, Then Fuzzy Match

We first try exact match from aliases or DB lookup. If that fails, we fuzzy match using `difflib.get_close_matches()`:

- Handles typos: `"bwm"` → `"bmw"`
- Improves badge match: `"gts apollo"` → `"gts apollo blue"`

This gives flexibility without full ML/NLP dependency.

For each n-gram, we check:
	•	Does it exactly match any known value from the DB for that field?
	•	If not, use fuzzy matching (difflib.get_close_matches) to get a near-match.

Why fuzzy matching?

Because real-world typos exist:
	•	"bwm" instead of "bmw"
	•	"automatc" instead of "automatic"
	•	"klugger" instead of "kluger"

Fuzzy match handles these cases with reasonable tolerance without going full ML/NLP. But we only use it as a fallback — because it can also introduce false positives.

### 5. Score the Match

We then go through every vehicle in the DB and check how many of the extracted fields match. Here’s how we score:
	•	+2 points for make, model, badge — these are the strongest identifiers
	•	+1 point for fuel_type, transmission_type, drive_type
	•	+1 bonus point if all three core fields match

This weighting gives the most credit to vehicles that match on “what it is” (like "Toyota Corolla Ascent"), but still rewards extra fields if present.

Max score is capped at 10.

### 6. Break Ties with Listing Count

If two vehicles score equally, we pick the one with **more listings** — this mimics real-world popularity as a tiebreaker.

#### Why
Why this? Imagine we have two cars with the same make/model/badge/fuel match, but one of them is a niche variant nobody buys.

So if two vehicles tie on score, we break the tie by preferring the one with the higher number of listings. This is a proxy for how common it is.

---

## ✅ Example Output

```
Input: Volkswagen Golf 110TSI Comfortline Petrol Automatic Front Wheel Drive
Vehicle ID: 4749339721203712
Confidence: 10

Input: VW Amarok Ultimate
Vehicle ID: 4951649860714496
Confidence: 7

Input: VW Golf R with engine swap from Toyota 86 GT
Vehicle ID: 5824662093168640
Confidence: 7
```

---

## Design Choices and Why We Didn’t Use AI

You might wonder — why not just vectorize the sentence and run a nearest-neighbor search? Or use spaCy or OpenAI embeddings?

Because:
	•	This is small data. The entire DB is <1k rows — rule-based wins.
	•	We’re not trying to understand the sentence, we’re trying to pull out structured fields from it.
	•	A black-box ML model would make debugging painful.
	•	Rule-based logic is transparent, predictable, and easy to tune incrementally.

That said, we’ve left the door open for future NLP enhancements in fuzzy matching if needed.

## Why Not Hardcode Everything?

We started with a `FIELD_ALIASES` dict, but it's not scalable.

### Pros:
- Fast
- Easy to debug
- Covers common edge cases

### Cons:
- Manual effort grows exponentially
- No typo tolerance unless you guess them ahead of time
- Hard to audit when long

### Better Long-Term Strategy:
1. Normalize text (lowercase, replace &, /, -, etc.)
2. Load aliases from `FIELD_ALIASES.yaml` or CSV
3. Apply fuzzy matching if no alias or exact match found

This makes your logic **data-driven**, not hardcoded.

---

## 🧪 Running the Code

### Requirements

- Python 3.7+
- No external libraries needed. Only `sqlite3` is used.

### Initialize DB

If starting fresh, create the SQLite DB from `data.sql`:

```python
python3 setup_db.py
```

This creates `vehicles.db` locally.

### Run Matcher

```python
python3 main.py
```

This reads `inputs.txt`, queries the DB, and prints matched Vehicle ID + Confidence.

### If you want to test a single string (CLI input mode):

```python
python3 main.py --input "VW Golf 110TSI Comfortline Petrol Automatic FWD"
```

This will match that one description against your vehicle database and print the vehicle ID and confidence score.

---

## 🤝 Submission Checklist

✅ `vehicles.db` or schema setup from `data.sql`  
✅ `inputs.txt` file  
✅ `main.py` script with match results  
✅ Clean, understandable logic  
✅ Confidence scoring included  
✅ Optional: notes on how to extend or improve  

---

## ✍️ Author Notes

This solution was deliberately kept lightweight and interpretable. It’s designed to scale gracefully with improvements like:

- Data-driven alias dictionaries (YAML)
- Better fuzzy match libraries (RapidFuzz, etc.)
- Embedding-based semantic matching (in future)

For now, it’s fast, debuggable, and accurate — and explains itself clearly.
