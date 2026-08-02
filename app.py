from flask import Flask, render_template, request, send_file
import os
import joblib
import sqlite3
from datetime import datetime

from utils.analyzer import analyze_email
from utils.url_checker import extract_urls, analyze_urls
from utils.pdf_generator import generate_report
from utils.analytics import get_statistics

app = Flask(__name__)

# ==========================================
# Load AI Model
# ==========================================

model = joblib.load("model/phishing_model.pkl")


# ==========================================
# Initialize Database
# ==========================================

def init_database():

    conn = sqlite3.connect("dataset/database.db")
    cursor = conn.cursor()

    cursor.execute("""

    CREATE TABLE IF NOT EXISTS scans(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        email TEXT,

        prediction TEXT,

        confidence REAL,

        scan_time TEXT

    )

    """)

    conn.commit()
    conn.close()


init_database()


# ==========================================
# Save Scan
# ==========================================

def save_scan(email, prediction, confidence):

    conn = sqlite3.connect("dataset/database.db")
    cursor = conn.cursor()

    cursor.execute("""

    INSERT INTO scans
    (email,prediction,confidence,scan_time)

    VALUES(?,?,?,?)

    """,

    (

        email,

        prediction,

        confidence,

        datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    ))

    conn.commit()
    conn.close()


# ==========================================
# Home Page
# ==========================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================
# Predict
# ==========================================

@app.route("/predict", methods=["POST"])
def predict():

    email = request.form.get("email", "").strip()

    uploaded_file = request.files.get("email_file")

    if uploaded_file and uploaded_file.filename != "":

        email = uploaded_file.read().decode("utf-8")

    if email == "":

        return render_template(

            "index.html",

            prediction="Please enter an email."

        )

    # =====================================
    # AI Prediction
    # =====================================

    prediction = model.predict([email])[0]

    probability = model.predict_proba([email])[0]

    confidence = round(max(probability) * 100, 2)

    # =====================================
    # Keyword Analysis
    # =====================================

    reasons, found_words = analyze_email(email)

    # =====================================
    # URL Analysis
    # =====================================

    urls = extract_urls(email)

    url_analysis, url_risk = analyze_urls(urls)

    url_count = len(urls)

    email_length = len(email)

    suspicious_count = len(found_words)

    # =====================================
    # Prediction Result
    # =====================================

    if prediction == 1:

        result = "🚨 Phishing Email Detected"

    else:

        result = "✅ Legitimate Email"

    # =====================================
    # Risk Level
    # =====================================

    if prediction == 1:

        if confidence >= 90:

            risk = "HIGH"

        elif confidence >= 60:

            risk = "MEDIUM"

        else:

            risk = "LOW"

    else:

        risk = "LOW"

    # =====================================
    # Security Score
    # =====================================

    security_score = 100

    security_score -= url_risk

    security_score -= suspicious_count * 5

    if prediction == 1:

        security_score -= 20

    security_score = max(0, min(100, security_score))
    # =====================================
    # AI Explanation & Recommendations
    # =====================================

    if prediction == 1:

        explanation = (
            "The AI detected phishing indicators such as "
            "suspicious keywords, unsafe links, or malicious writing."
        )

        recommendations = [
            "❌ Do NOT click any links.",
            "❌ Do NOT download attachments.",
            "📞 Verify the sender through another channel.",
            "🚨 Report this email as phishing."
        ]

    else:

        explanation = (
            "The AI found no major phishing indicators "
            "and classified this email as legitimate."
        )

        recommendations = [
            "✅ Email appears safe.",
            "✅ Continue to stay alert.",
            "🔒 Verify links before clicking."
        ]

    # =====================================
    # Save Scan
    # =====================================

    save_scan(
        email=email,
        prediction=result,
        confidence=confidence
    )

    # =====================================
    # Generate PDF Report
    # =====================================

    generate_report(
        result,
        f"{confidence:.2f}%",
        risk,
        reasons,
        urls
    )

    # =====================================
    # Scan Time
    # =====================================

    scan_time = datetime.now().strftime("%d %b %Y %I:%M %p")

    # =====================================
    # Render HTML
    # =====================================

    return render_template(

        "index.html",

        email=email,

        prediction=result,

        confidence=f"{confidence:.2f}%",

        confidence_value=confidence,

        risk=risk,

        reasons=reasons,

        found_words=found_words,

        urls=urls,

        url_analysis=url_analysis,

        url_risk=url_risk,

        security_score=security_score,

        url_count=url_count,

        email_length=email_length,

        suspicious_count=suspicious_count,

        explanation=explanation,

        recommendations=recommendations,

        scan_time=scan_time

    )    
# ==========================================
# Scan History
# ==========================================

@app.route("/history")
def history():

    conn = sqlite3.connect("dataset/database.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            prediction,
            confidence,
            scan_time
        FROM scans
        ORDER BY id DESC
        LIMIT 20
    """)

    scans = cursor.fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        scans=scans
    )


# ==========================================
# Analytics Dashboard
# ==========================================

@app.route("/analytics")
def analytics():

    stats = get_statistics()

    return render_template(
        "analytics.html",
        stats=stats
    )


# ==========================================
# Download PDF Report
# ==========================================

@app.route("/download-report")
def download_report():

    pdf_path = "reports/report.pdf"

    if os.path.exists(pdf_path):

        return send_file(
            pdf_path,
            as_attachment=True
        )

    return "PDF report not found."


# ==========================================
# Run Flask
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True
    )    
