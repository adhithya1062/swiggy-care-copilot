
import torch
import torch.nn as nn
import joblib

from sentence_transformers import SentenceTransformer


class TicketMLP(nn.Module):

    def __init__(self, input_size=384, num_classes=6):
        super().__init__()

        self.network = nn.Sequential(
            nn.Linear(input_size, 128),
            nn.ReLU(),
            nn.Dropout(0.3),

            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(0.2),

            nn.Linear(64, num_classes)
        )

    def forward(self, x):
        return self.network(x)


# Load saved artifacts
device = torch.device("cpu")

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

label_encoder = joblib.load(
    "models/ticket_label_encoder.pkl"
)

classifier = TicketMLP(
    input_size=384,
    num_classes=len(label_encoder.classes_)
)

classifier.load_state_dict(
    torch.load(
        "models/ticket_mlp.pth",
        map_location=device,
        weights_only=True
    )
)

classifier.eval()


def classify_ticket(text):

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Ticket text cannot be empty.")

    embedding = embedding_model.encode(
        [text],
        convert_to_numpy=True
    )

    input_tensor = torch.tensor(
        embedding,
        dtype=torch.float32
    )

    classifier.eval()

    with torch.no_grad():
        logits = classifier(input_tensor)
        probabilities = torch.softmax(logits, dim=1)

    predicted_index = probabilities.argmax(dim=1).item()

    category = label_encoder.inverse_transform(
        [predicted_index]
    )[0]

    confidence = probabilities[0, predicted_index].item()

    return {
        "category": category,
        "confidence": round(float(confidence), 4)
    }
