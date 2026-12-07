# Password Keeper — Progress Notes

## Last session: Dec 6, 2026

### Done
- Polish from Dec 5: renamed `words_count` -> `word_count`, moved `MIN_WORDS` / `MAX_WORDS` up with the constants,
  fixed separator spacing, wrapped the demo print in `if __name__ == "__main__":`
- Unit tests (stdlib `unittest`, no pytest) in `tests/`
  - `tests/test_generator.py` (26 tests): `load_wordlist` (real list, duplicates, blanks, wrong count, no-tab line)
    and `generate_passphrase` (piece counts, exactly one capital, allowed symbols/digits, separators,
    `t-shirt` edge case, randomness, validation boundaries 3 and 10)
  - `tests/test_api.py` (6 tests): FastAPI `TestClient` for 200, query params, 400s, and 422
  - Run all: `.venv\Scripts\python.exe -m unittest discover -s tests -v` -> 32 tests OK
- Added `.gitignore` (`__pycache__/`, `.venv/`, `.idea/`); untracked `.idea/` with `git rm -r --cached`
- FastAPI endpoint `GET /passphrase` in `main.py`
  - Query params: `word_count`, `digit_count`, `symbol_count`, `separator` (same defaults as the generator)
  - Returns `{"passphrase": "..."}`
  - `ValueError` -> `HTTPException(status_code=400, detail=str(error)) from error`
  - Run server: `.venv\Scripts\fastapi.exe dev main.py` -> http://127.0.0.1:8000/passphrase and `/docs`

### Decisions
- Tests split on `_` (not `-`) because some EFF words contain hyphens (`t-shirt`)
- Validation stays in `generate_passphrase` (plain Python errors); the endpoint translates them to HTTP,
  so the generator stays reusable and web-free
- 400 = bad user input (our `HTTPException`); 422 = FastAPI type check failed (e.g. `word_count=abc`); 500 = unhandled crash
- Web tests live in their own file (`test_api.py`), separate from generator tests

### Lessons learned
- Function parameters not in the URL path become query parameters; type hints convert and validate them
- An unhandled exception in an endpoint becomes a 500 Internal Server Error
- `TestClient(app)` sends fake requests to the app with no server running
- `.gitignore` doesn't affect files already tracked; untrack with `git rm --cached`

### Open items / polish
- Edge case: a word-list line with no tab raises IndexError; consider a clear ValueError (update its test if changed)
- Edge case: `generate_passphrase([])` raises IndexError; consider a clear ValueError
- Empty separator `""` is accepted; decide if that's intended
- `app = FastAPI()` sits between imports and constants; consider moving it below the constants

### Next steps
1. Strength meter
2. Rate limiting on login

---

## Session: Dec 5, 2026

### Done
- Moved `eff_large_wordlist.txt` into `app/data/` (7,776 lines, `11111<TAB>word`, LF endings)
- Wrote `load_wordlist(wordlist_path)` in `main.py`
  - Path built with `Path(__file__).parent / "app" / "data" / ...` (module-level constant)
  - Splits each line on `\t`, keeps index 1, `.strip()`s each word
  - Validates: no duplicates (set vs list length), no blanks (`any()`), exact count == 7776
  - Tested: set count to 7775 -> ValueError raised; reverted
- Wrote `generate_passphrase(words, words_count=4, digit_count=2, symbol_count=1, separator="-")`
  - Validates: 3 <= words_count <= 10, counts non-negative, separator is 1 non-alphanumeric char (or "")
  - Picks words with `secrets.choice(words)` (parameter, not global)
  - Capitalizes one random letter (`isalpha()` skips the hyphen in words like `t-shirt`; rebuilt with slicing)
  - Digits via `secrets.randbelow(10)`, symbols from `PASSPHRASE_SYMBOLS = "$%@#!?*"`
  - Shuffles pieces with `secrets.SystemRandom().shuffle()` (in place, returns None)
  - Verified with several runs, e.g. `dispatch-9-2-alright-barbell-$-underling`

### Decisions
- Separator: default `-` (readable, widely accepted); kept as a parameter
- Digits and symbols can land anywhere, including first or last (plain shuffle)
- Capital only on letters, chosen before pieces are combined
- Default 4 words (~61 bits); min 3, max 10. App autofills, so length isn't a burden
- Master password: 6+ words (`word_count=6`)
- Symbols string must have no duplicates (duplicates bias `secrets.choice`)

### Lessons learned
- `str.split()` with no argument splits on tabs too; use `splitlines()` then `split("\t")`
- `raise` (not `print`) for validation; deliberately break a check to confirm it fires
- Scripts don't display return values; `print()` them
- Watch for a global (`WORDS`) used in place of a parameter (`words`)
