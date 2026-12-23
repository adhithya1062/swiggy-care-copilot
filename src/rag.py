
import re
import json
import numpy as np

from pathlib import Path
from sentence_transformers import SentenceTransformer


ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "data/raw/policies.md"
CHUNK_DIR = ROOT / "data/processed/policy_chunks"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MIN_SCORE = 0.40

_embedding_model = None
_section_chunks = None
_fixed_chunks = None
_section_embeddings = None
_fixed_embeddings = None


def load_policy():
    return POLICY_PATH.read_text(encoding="utf-8")


def section_chunker():
    text = load_policy()

    sections = re.split(
        r"(?=^## P\d{2} - )",
        text,
        flags=re.MULTILINE
    )

    chunks = []

    for section in sections:
        section = section.strip()

        if not section.startswith("## P"):
            continue

        match = re.match(r"## (P\d{2}) - (.+)", section)

        if match:
            policy_id = match.group(1)

            chunks.append({
                "chunk_id": f"{policy_id}_section",
                "policy_id": policy_id,
                "text": section
            })

    return chunks


def fixed_chunker(chunk_size=200):
    text = load_policy()

    sections = re.split(
        r"(?=^## P\d{2} - )",
        text,
        flags=re.MULTILINE
    )

    chunks = []

    for section in sections:
        section = section.strip()

        if not section.startswith("## P"):
            continue

        match = re.match(r"## (P\d{2}) - ", section)

        if not match:
            continue

        policy_id = match.group(1)

        for start in range(0, len(section), chunk_size):
            chunk_text = section[start:start + chunk_size]

            chunks.append({
                "chunk_id": f"{policy_id}_fixed_{start // chunk_size + 1}",
                "policy_id": policy_id,
                "text": chunk_text
            })

    return chunks


def get_embedding_model():
    global _embedding_model

    if _embedding_model is None:
        _embedding_model = SentenceTransformer(MODEL_NAME)

    return _embedding_model


def cosine_sim(a, b):
    a = np.asarray(a)
    b = np.asarray(b)

    denominator = np.linalg.norm(a) * np.linalg.norm(b)

    if denominator == 0:
        return 0.0

    return float(np.dot(a, b) / denominator)


def initialize():
    global _section_chunks
    global _fixed_chunks
    global _section_embeddings
    global _fixed_embeddings

    if _section_chunks is not None:
        return

    model = get_embedding_model()

    _section_chunks = section_chunker()
    _fixed_chunks = fixed_chunker()

    _section_embeddings = model.encode(
        [chunk["text"] for chunk in _section_chunks],
        convert_to_numpy=True,
        show_progress_bar=False
    )

    _fixed_embeddings = model.encode(
        [chunk["text"] for chunk in _fixed_chunks],
        convert_to_numpy=True,
        show_progress_bar=False
    )


def save_chunks():
    initialize()

    CHUNK_DIR.mkdir(parents=True, exist_ok=True)

    for chunk, vector in zip(
        _section_chunks,
        _section_embeddings
    ):
        output = {
            "chunk_id": chunk["chunk_id"],
            "policy_id": chunk["policy_id"],
            "original_text": chunk["text"],
            "vector": vector.tolist()
        }

        output_path = CHUNK_DIR / f"{chunk['chunk_id']}.json"

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(output, file, ensure_ascii=False, indent=2)

    print("Saved section chunks:", len(_section_chunks))
    print("Embedding dimensions:", _section_embeddings.shape[1])
    print("Location:", CHUNK_DIR)


def retrieve(query, k=3, chunk_type="section"):
    initialize()

    if not isinstance(query, str) or not query.strip():
        return []

    model = get_embedding_model()

    if chunk_type == "section":
        chunks = _section_chunks
        embeddings = _section_embeddings

    elif chunk_type == "fixed":
        chunks = _fixed_chunks
        embeddings = _fixed_embeddings

    else:
        raise ValueError("chunk_type must be 'section' or 'fixed'")

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        show_progress_bar=False
    )[0]

    scores = [
        cosine_sim(query_embedding, vector)
        for vector in embeddings
    ]

    ranked_indices = np.argsort(scores)[::-1][:k]

    results = []

    for index in ranked_indices:
        results.append({
            "chunk_id": chunks[index]["chunk_id"],
            "policy_id": chunks[index]["policy_id"],
            "text": chunks[index]["text"],
            "score": float(scores[index])
        })

    return results


def keyword_retrieve(query, chunks=None, k=3):
    if chunks is None:
        initialize()
        chunks = _section_chunks

    query_words = set(
        re.findall(r"\b[a-z0-9]+\b", query.lower())
    )

    scored_chunks = []

    for chunk in chunks:
        text_words = set(
            re.findall(r"\b[a-z0-9]+\b", chunk["text"].lower())
        )

        score = len(query_words.intersection(text_words))

        scored_chunks.append((score, chunk))

    scored_chunks.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        {
            "chunk_id": chunk["chunk_id"],
            "policy_id": chunk["policy_id"],
            "text": chunk["text"],
            "score": score
        }
        for score, chunk in scored_chunks[:k]
    ]


def build_prompt(query, context):
    return f"""
Goal:
Answer customer questions using the provided policy context.

Context:
{context}

Question:
{query}

Constraints:
- Answer only using the supplied context.
- Do not invent policy information.
- Cite the policy ID or MEMORY source.
- If the context does not contain the answer, refuse.
- Keep the answer under 80 words.

Format:
Give a clear and concise customer-support answer.
End with the source tag.

Example:
Context: [P01] Orders arriving 60 minutes late receive 100 INR.
Question: My order was 60 minutes late. What compensation do I get?
Answer: You receive a 100 INR wallet credit. [P01]

Example:
Context: [MEMORY] The user's name is Aarav.
Question: What is my name?
Answer: Your name is Aarav. [MEMORY]

If no relevant information exists, return exactly:
No policy found for this question.
""".strip()


def mock_llm(query, context):
    if not context or not context.strip():
        return "No policy found for this question."

    first_chunk = context.strip().split("\n\n")[0]

    match = re.search(
        r"\[(P\d{2}|MEMORY)\]",
        first_chunk
    )

    if not match:
        return "No policy found for this question."

    source = match.group(1)

    policy_text = re.sub(
        r"^\[(P\d{2}|MEMORY)\]\s*",
        "",
        first_chunk.strip()
    )

    # Remove a policy heading, if present.
    policy_text = re.sub(
        r"^## P\d{2} - [^\n]*\s*",
        "",
        policy_text
    )

    words = policy_text.split()

    policy_text = " ".join(words[:75])

    if not policy_text:
        return "No policy found for this question."

    return f"{policy_text} [{source}]"


def answer(query):
    if not isinstance(query, str) or not query.strip():
        return "No policy found for this question."

    results = retrieve(
        query,
        k=3,
        chunk_type="section"
    )

    if not results or results[0]["score"] < MIN_SCORE:
        return "No policy found for this question."

    first_result = results[0]

    context = (
        f"[{first_result['policy_id']}] "
        f"{first_result['text']}"
    )

    return mock_llm(query, context)


if __name__ == "__main__":
    initialize()
    save_chunks()

    print("\nTest query:")
    print(answer(
        "My order arrived 65 minutes late. What compensation will I receive?"
    ))
