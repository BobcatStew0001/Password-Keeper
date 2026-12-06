from pathlib import Path

WORDLIST_PATH = Path(__file__).parent / "app" / "data" / "eff_large_wordlist.txt"
EXPECTED_WORD_COUNT = 7776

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

