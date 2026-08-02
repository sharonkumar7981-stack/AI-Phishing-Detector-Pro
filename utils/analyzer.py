def analyze_email(email):

    reasons = []

    suspicious_words = [
        "verify",
        "password",
        "bank",
        "otp",
        "urgent",
        "click",
        "login",
        "claim",
        "winner",
        "gift",
        "free",
        "limited",
        "security",
        "account",
        "update"
    ]

    email_lower = email.lower()

    found_words = []

    for word in suspicious_words:
        if word in email_lower:
            found_words.append(word)
            reasons.append(f"Found suspicious word: '{word}'")

    if "http://" in email_lower or "https://" in email_lower:
        reasons.append("Contains a URL")

    if len(reasons) == 0:
        reasons.append("No suspicious indicators found")

    return reasons, found_words