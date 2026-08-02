@app.route("/predict", methods=["POST"])
def predict():

    # Get email from the form
    email = request.form["email"]

    # AI prediction
    prediction = model.predict([email])[0]

    # Confidence score
    probability = model.predict_proba([email])[0]
    confidence = max(probability) * 100

    # Analyze email
    reasons, found_words = analyze_email(email)

    # Extract URLs
    urls = extract_urls(email)

    # Decide result
    if prediction == 1:
        result = "🚨 Phishing Email Detected"
    else:
        result = "✅ Legitimate Email"

    # Send data to HTML page
    return render_template(
        "index.html",
        prediction=result,
        confidence=f"{confidence:.2f}%",
        reasons=reasons,
        found_words=found_words,
        urls=urls
    )