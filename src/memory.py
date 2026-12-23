
import re

from src.rag import get_embedding_model, cosine_sim


MAX_CONTEXT_TOKENS = 150


class Memory:
    """Manage conversation buffer, key facts and vector-based memory."""

    def __init__(self):
        self.buffer = []
        self.key_facts = {}
        self.vector_memory = []
        self.turn_number = 0

    def add_turn(self, role, text):
        """Store a conversation message and embed every user turn."""

        if role not in ("user", "AI"):
            raise ValueError("Role must be 'user' or 'AI'.")

        text = str(text)

        self.buffer.append({
            "role": role,
            "text": text
        })

        if role == "user":
            self.turn_number += 1
            self._update_key_facts(text)

            model = get_embedding_model()

            embedding = model.encode(
                [text],
                convert_to_numpy=True,
                show_progress_bar=False
            )[0]

            self.vector_memory.append({
                "turn_number": self.turn_number,
                "text": text,
                "embedding": embedding
            })

    def _update_key_facts(self, text):
        """Extract customer name, city and most recent order ID."""

        name_match = re.search(
            r"\b(?:I am|I'm|My name is)\s+([A-Z][a-z]+)",
            text,
            re.IGNORECASE
        )

        if name_match:
            self.key_facts["name"] = name_match.group(1).capitalize()

        city_match = re.search(
            r"\bfrom\s+([A-Z][a-z]+)",
            text,
            re.IGNORECASE
        )

        if city_match:
            self.key_facts["city"] = city_match.group(1).capitalize()

        order_match = re.search(
            r"\bORD\d{6}\b",
            text,
            re.IGNORECASE
        )

        if order_match:
            self.key_facts["last_order_id"] = order_match.group(0).upper()

    def recall(self, query, k=2):
        """Return the k most similar previous user turns."""

        if not self.vector_memory:
            return []

        model = get_embedding_model()

        query_embedding = model.encode(
            [query],
            convert_to_numpy=True,
            show_progress_bar=False
        )[0]

        scored = []

        for item in self.vector_memory:
            similarity = cosine_sim(
                query_embedding,
                item["embedding"]
            )

            scored.append({
                "turn_number": item["turn_number"],
                "text": item["text"],
                "similarity": float(similarity)
            })

        scored.sort(
            key=lambda x: x["similarity"],
            reverse=True
        )

        return scored[:k]

    def history_for_prompt(self):
        """Return the most recent conversation messages within 150 words."""

        selected = []
        token_count = 0

        for message in reversed(self.buffer):

            message_tokens = len(message["text"].split())

            if token_count + message_tokens > MAX_CONTEXT_TOKENS:
                break

            selected.append(message)
            token_count += message_tokens

        selected.reverse()

        return {
            "messages": selected,
            "token_count": token_count,
            "older_turns_dropped": len(selected) < len(self.buffer)
        }
