
import re
import nltk
import numpy as np
import pandas as pd
import joblib

from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    f1_score
)

nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)
nltk.download("stopwords", quiet=True)

STOP_WORDS = set(stopwords.words("english"))
STEMMER = PorterStemmer()


def clean_text(text):

    text = str(text).lower()
    text = re.sub(r"http\S+|www\.\S+", "", text)
    text = re.sub(r"@\w+", "", text)
    text = re.sub(r"#\w+", "", text)
    text = re.sub(r"\border\s*#?\s*ord\d+\b", "", text)
    text = re.sub(r"\bord\d+\b", "", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return word_tokenize(text)


def preprocess_text(text):

    tokens = clean_text(text)

    return [
        STEMMER.stem(word)
        for word in tokens
        if word not in STOP_WORDS and len(word) > 1
    ]


def tfidf_manual(documents):

    tokenized_documents = [
        doc.split() for doc in documents
    ]

    total_documents = len(tokenized_documents)

    vocabulary = sorted(set(
        word
        for doc in tokenized_documents
        for word in doc
    ))

    result = np.zeros(
        (total_documents, len(vocabulary))
    )

    for j, term in enumerate(vocabulary):

        document_frequency = sum(
            1 for doc in tokenized_documents
            if term in doc
        )

        idf = np.log(
            total_documents / document_frequency
        )

        for i, doc in enumerate(tokenized_documents):

            term_frequency = (
                doc.count(term) / len(doc) if doc else 0
            )

            result[i, j] = term_frequency * idf

    return result, vocabulary


def train_classifier():

    tickets = pd.read_csv("data/raw/tickets.csv")

    X = tickets["ticket_text"].astype(str)
    y = tickets["category"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                tokenizer=preprocess_text,
                token_pattern=None,
                lowercase=False
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    print("\nTraining TF-IDF + Logistic Regression...")

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    print("\nCLASSIFICATION RESULTS")

    print("Accuracy:", round(
        accuracy_score(y_test, predictions), 4
    ))

    print("Macro F1:", round(
        f1_score(y_test, predictions, average="macro"), 4
    ))

    print("\nCLASSIFICATION REPORT")

    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

    print("\nCONFUSION MATRIX")

    print(confusion_matrix(
        y_test,
        predictions,
        labels=model.classes_
    ))

    print("\nTEST SAMPLES PER CATEGORY")

    print(y_test.value_counts().sort_index())

    joblib.dump(model, "models/ticket_classifier.pkl")

    print("\nModel saved: models/ticket_classifier.pkl")

    return model


if __name__ == "__main__":

    train_classifier()

def classify_ticket(text):
    from src.ticket_inference import classify_ticket as predict
    return predict(text)
