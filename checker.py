import math
import re
import hashlib
import requests
import random
import string

with open("topPasswords.txt", "r", encoding="utf-8") as f:
    TOP_PASSWORDS = set(p.strip() for p in f.readlines())

def calculate_entropy(password: str) -> float:
    pool = 0
    if re.search(r"[a-z]", password):
        pool += 26
    if re.search(r"[A-Z]", password):
        pool += 26
    if re.search(r"[0-9]", password):
        pool += 10
    if re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        pool += 32
    if pool == 0:
        return 0
    return len(password) * math.log2(pool)


def check_pwned_password(password: str) -> int:
    sha1 = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
    prefix, suffix = sha1[:5], sha1[5:]

    try:
        url = f"https://api.pwnedpasswords.com/range/{prefix}"
        response = requests.get(url, timeout=5)
        if response.status_code != 200:
            return -1
    except:
        return -1
    for line in response.text.splitlines():
        h, count = line.split(":")
        if h == suffix:
            return int(count)
    return 0

def check_password(password: str) -> dict:
    result = {}
    result['length'] = len(password)
    result['has_lower'] = bool(re.search(r"[a-z]", password))
    result['has_upper'] = bool(re.search(r"[A-Z]", password))
    result['has_digit'] = bool(re.search(r"[0-9]", password))
    result['has_special'] = bool(re.search(r"[!@#$%^&*(),.?\":{}|<>]", password))
    result['common_local'] = password in TOP_PASSWORDS
    entropy = calculate_entropy(password)
    result['entropy'] = round(entropy, 2)
    pwned_count = check_pwned_password(password)
    result['pwned_count'] = pwned_count

    if result['common_local'] or pwned_count > 0 or entropy < 28:
        result['strength'] = "Weak 🔴"
    elif entropy < 50:
        result['strength'] = "Medium 🟡"
    else:
        result['strength'] = "Strong 🟢"

    tips = []
    if result['length'] < 8:
        tips.append("Make your password longer than 8 characters")
    if not result['has_upper']:
        tips.append("Add uppercase letters")
    if not result['has_lower']:
        tips.append("Add lowercase letters")
    if not result['has_digit']:
        tips.append("Add numbers")
    if not result['has_special']:
        tips.append("Add special characters")
    if result['common_local']:
        tips.append("Password is too common")
    if pwned_count > 0:
        tips.append(f"Password was found {pwned_count} times in leaks")

    result['tips'] = tips
    result['explanation'] = (
        f"Entropy: {entropy} (harder to guess = higher)\n"
        f"Leaks count: {pwned_count}\n"
        "Use tips above to improve your password."
    )

    return result

def generate_strong_password(length: int = 14) -> str:
    chars = string.ascii_lowercase + string.ascii_uppercase + string.digits + "!@#$%^&*()_+-="
    return ''.join(random.choice(chars) for _ in range(length))
