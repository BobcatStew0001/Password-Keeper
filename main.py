from pathlib import Path
import secrets
from fastapi import FastAPI, HTTPException
app = FastAPI()

WORDLIST_PATH = Path(__file__).parent / "app" / "data" / "eff_large_wordlist.txt"
EXPECTED_WORD_COUNT = 7776
PASSPHRASE_SYMBOLS = "$%@#!?*"
MIN_WORDS = 3
MAX_WORDS = 10

def load_wordlist(wordlist_path: Path) -> list[str]:
    text = wordlist_path.read_text(encoding="utf-8")
    words = []
    for line in text.splitlines():
        word_parts = line.split("\t")
        words.append(word_parts[1].strip())
    if len(set(words)) != len(words):
        raise ValueError("Duplicate words in file")
    if any(word == "" for word in words):
        raise ValueError("Empty words in file")
    if len(words) != EXPECTED_WORD_COUNT:
        raise ValueError(f"Expected {EXPECTED_WORD_COUNT} words in file, got {len(words)}")
    return words

WORDS = load_wordlist(WORDLIST_PATH)



def generate_passphrase(
    words: list[str],
    word_count: int = 4,
    digit_count: int = 2,
    symbol_count: int = 1,
    separator: str = "-",
) -> str:
    if not MIN_WORDS <= word_count <= MAX_WORDS:
        raise ValueError(f"Word Count must be between {MIN_WORDS} and {MAX_WORDS}, got {word_count}")
    if digit_count < 0 or symbol_count < 0:
        raise ValueError("Digit and Symbol Count must be non-negative")
    if len(separator) > 1 or separator.isalnum():
        raise ValueError(f"Separator must be one non-alphanumeric character, got {separator!r}")

    chosen_words = [secrets.choice(words) for _ in range(word_count)]
    word_index = secrets.randbelow(len(chosen_words))
    word = chosen_words[word_index]
    letter_positions = [i for i, ch in enumerate(word) if ch.isalpha()]
    char_index = secrets.choice(letter_positions)
    chosen_words[word_index] = (word[:char_index] + word[char_index].upper() + word[char_index + 1:])
    digits = [str(secrets.randbelow(10)) for _ in range(digit_count)]
    symbols = [secrets.choice(PASSPHRASE_SYMBOLS) for _ in range(symbol_count)]
    pieces = chosen_words + digits + symbols
    secrets.SystemRandom().shuffle(pieces)
    return separator.join(pieces)

@app.get("/passphrase")
def get_passphrase(
    word_count: int = 4,
    digit_count: int = 2,
    symbol_count: int = 1,
    separator: str = "-",
) -> dict[str, str]:
    try:
        passphrase = generate_passphrase(
            WORDS,
            word_count=word_count,
            digit_count=digit_count,
            symbol_count=symbol_count,
            separator=separator,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    return {"passphrase": passphrase}
if __name__ == "__main__":
    passphrase = generate_passphrase(WORDS)
    print(passphrase)