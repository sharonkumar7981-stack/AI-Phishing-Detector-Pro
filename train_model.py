import os
import glob
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

print("=" * 60)
print("AI PHISHING DETECTOR - MODEL TRAINING")
print("=" * 60)

csv_files = glob.glob("dataset/*.csv")

all_data = []

for file in csv_files:

    print(f"Loading: {os.path.basename(file)}")

    df = pd.read_csv(file)

    df = df.fillna("")

    # Dataset format 1
    if "subject" in df.columns and "body" in df.columns:
        df["text"] = df["subject"] + " " + df["body"]

    # Dataset format 2
    elif "text" in df.columns:
        df["text"] = df["text"]

    else:
        print(f"Skipping {file} (Unknown format)")
        continue

    all_data.append(df[["text", "label"]])

# Merge all datasets
data = pd.concat(all_data, ignore_index=True)

print("\nTotal Emails:", len(data))

X = data["text"]
y = data["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            stop_words="english",
            max_features=10000
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000
        )
    )
])

print("\nTraining model...\n")

model.fit(X_train, y_train)

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("=" * 60)
print(f"Accuracy : {accuracy*100:.2f}%")
print("=" * 60)

print(classification_report(y_test, predictions))

os.makedirs("model", exist_ok=True)

joblib.dump(model, "model/phishing_model.pkl")

print("\nModel saved successfully!")