import sqlite3

def get_statistics():

    conn = sqlite3.connect("dataset/database.db")
    cursor = conn.cursor()

    # Total scans
    cursor.execute("SELECT COUNT(*) FROM scans")
    total = cursor.fetchone()[0]

    # Phishing scans
    cursor.execute("""
        SELECT COUNT(*)
        FROM scans
        WHERE prediction LIKE '%Phishing%'
    """)
    phishing = cursor.fetchone()[0]

    # Legitimate scans
    cursor.execute("""
        SELECT COUNT(*)
        FROM scans
        WHERE prediction LIKE '%Legitimate%'
    """)
    legitimate = cursor.fetchone()[0]

    conn.close()

    if total == 0:
        rate = 0
    else:
        rate = round((phishing / total) * 100, 2)

    return {
        "total": total,
        "phishing": phishing,
        "legitimate": legitimate,
        "rate": rate
    }