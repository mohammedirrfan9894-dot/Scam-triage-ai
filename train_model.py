import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib

# 1. Namma Tanglish + Indian dataset load pannudhu
df_local = pd.read_csv("data/messages.csv")[["text", "label"]]

# 2. Kaggle-oda periya spam.csv load panni merge pannudhu
df_kaggle = pd.read_csv("data/spam.csv", encoding="latin-1")[["v1", "v2"]]
df_kaggle.columns = ["label", "text"]
df_kaggle["label"] = df_kaggle["label"].map({"ham": "safe", "spam": "scam"})

df = pd.concat([df_local, df_kaggle], ignore_index=True)

# 3. Clean data: empty rows & duplicates remove pannudhu
df = df.dropna(subset=["text", "label"]).drop_duplicates(subset=["text"])
df["text"] = df["text"].astype(str).str.strip().str.lower()

print(f"Total clean messages: {len(df)}")
print(df["label"].value_counts())

# 4. Split data (80% train, 20% test)
X_train, X_test, y_train, y_test = train_test_split(
    df["text"], df["label"], test_size=0.20, random_state=42, stratify=df["label"]
)

# 5. TF-IDF Vectorizer
vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),
    max_features=20000,
    sublinear_tf=True,
    stop_words="english"
)
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# 6. Train Logistic Regression model
model = LogisticRegression(class_weight="balanced", max_iter=1000)
model.fit(X_train_vec, y_train)

# 7. Evaluate model accuracy
preds = model.predict(X_test_vec)
print("\n--- Model Evaluation Report ---")
print(classification_report(y_test, preds))

# 8. Save model & vectorizer
joblib.dump(model, "model.pkl")
joblib.dump(vectorizer, "vectorizer.pkl")
print("Success! model.pkl and vectorizer.pkl saved.")