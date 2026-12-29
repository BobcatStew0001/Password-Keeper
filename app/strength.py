import math
import string

WORD_CHOICE = 7776
SYMBOL_STRENGTH = 7
DIGIT_STRENGTH = 10


def strength_label(bits: float) -> str:
    if bits < 50:
        return "Weak"
    elif bits < 70:
        return "Fair"
    elif bits < 100:
        return "Strong"
    else:
        return "Very Strong"

def estimate_password_strength(word_count: int, digit_count: int, symbol_count: int) -> dict[str, object]:
    if digit_count < 0 or symbol_count < 0 or word_count < 3:
        raise ValueError("Invalid Digit Count or Symbol Count")
    bits = round(
        word_count * math.log2(WORD_CHOICE)
        + symbol_count * math.log2(SYMBOL_STRENGTH)
        +digit_count * math.log2(DIGIT_STRENGTH) ,
        1)
    return {"bits": bits, "label": strength_label(bits)}

def password_pool(password: str) -> int:
    passphrase_pool = 0
    if any(ch in string.ascii_lowercase for ch in password):
        passphrase_pool += 26
    if any(ch in string.ascii_uppercase for ch in password):
        passphrase_pool += 26
    if any(ch in string.punctuation for ch in password):
        passphrase_pool += 32
    if any(ch in string.digits for ch in password):
        passphrase_pool += 10
    return passphrase_pool

def user_password_strength(user_password: str) -> dict[str, object]:
    pool = password_pool(user_password)
    if pool == 0:
        return {"bits":0.0, "label": "Weak"}
    bits = round(len(user_password) * math.log2(pool), 1)
    return {"bits": float(bits), "label": strength_label(bits)}