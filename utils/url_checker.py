import re
from urllib.parse import urlparse

# Extract URLs
def extract_urls(text):
    pattern = r'https?://[^\s]+'
    return re.findall(pattern, text)


# Analyze URLs
def analyze_urls(urls):

    results = []
    risk_score = 0

    suspicious_domains = [
        ".xyz",
        ".top",
        ".click",
        ".live",
        ".gq",
        ".tk",
        ".cf",
        ".ml"
    ]

    shorteners = [
        "bit.ly",
        "tinyurl.com",
        "t.co",
        "goo.gl",
        "is.gd"
    ]

    for url in urls:

        issues = []

        parsed = urlparse(url)
        domain = parsed.netloc.lower()

        # HTTP check
        if url.startswith("http://"):
            issues.append("Uses insecure HTTP")
            risk_score += 20

        # URL shortener
        if any(short in domain for short in shorteners):
            issues.append("Shortened URL")
            risk_score += 20

        # IP Address URL
        if re.match(r'^\d+\.\d+\.\d+\.\d+$', domain):
            issues.append("Uses IP Address")
            risk_score += 25

        # Suspicious TLD
        if any(domain.endswith(ext) for ext in suspicious_domains):
            issues.append("Suspicious Domain")
            risk_score += 15

        if not issues:
            issues.append("Looks Safe")

        results.append({
            "url": url,
            "issues": issues
        })

    risk_score = min(100, risk_score)

    return results, risk_score