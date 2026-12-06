# Password Keeper — Progress Notes

## Last session: Dec 5, 2026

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
- Master password: 6+ words (`words_count=6`)
- Symbols string must have no duplicates (duplicates bias `secrets.choice`)

### Lessons learned
- `str.split()` with no argument splits on tabs too; use `splitlines()` then `split("\t")`
- `raise` (not `print`) for validation; deliberately break a check to confirm it fires
- Scripts don't display return values; `print()` them
- Watch for a global (`WORDS`) used in place of a parameter (`words`)

### Open items / polish
- Rename `words_count` -> `word_count`; fix the double space in `separator: str  = "-"`
- Move `MIN_WORDS` / `MAX_WORDS` up with the other constants
- Edge case: a line with no tab crashes with IndexError; consider a clear ValueError
- Commit the latest changes

### Next steps
1. Unit tests: test properties (word count, exactly one capital, digit/symbol counts, errors on bad input)
2. FastAPI endpoint
3. Strength meter
4. Rate limiting on login
