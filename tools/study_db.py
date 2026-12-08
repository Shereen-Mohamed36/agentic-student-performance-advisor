from pathlib import Path
import sys

import chromadb
from chromadb.errors import NotFoundError
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2 import ONNXMiniLM_L6_V2


PROJECT_DIR = Path(__file__).resolve().parents[1]
DOCUMENTS_DIR = PROJECT_DIR / "data" / "documents"
DATABASE_DIR = PROJECT_DIR / "artifacts" / "chroma_db"
ONNXMiniLM_L6_V2.DOWNLOAD_PATH = str(PROJECT_DIR / "artifacts" / "chroma_models")
COLLECTION_NAME = "study_guides"
CHUNK_WORDS = 90
OVERLAP_WORDS = 15


def split_into_chunks(text):
    chunks = []
    for paragraph in text.strip().split("\n\n"):
        words = paragraph.split()
        for start in range(0, len(words), CHUNK_WORDS - OVERLAP_WORDS):
            end = start + CHUNK_WORDS
            chunks.append(" ".join(words[start:end]))
            if end >= len(words):
                break
    return chunks


def build_database():
    ids = []
    passages = []
    embedding_texts = []
    metadata = []

    for file in sorted(DOCUMENTS_DIR.glob("*.txt")):
        title, body = file.read_text(encoding="utf-8").split("\n", 1)
        for number, passage in enumerate(split_into_chunks(body), start=1):
            ids.append(f"{file.stem}-{number}")
            passages.append(passage)
            embedding_texts.append(f"{title}\n{passage}")
            metadata.append({
                "title": title,
                "file": file.name,
                "chunk": number,
            })

    if not passages:
        raise ValueError("Put at least one study article in the documents folder.")

    client = chromadb.PersistentClient(path=str(DATABASE_DIR))
    model = DefaultEmbeddingFunction()
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=model,
        configuration={"hnsw": {"space": "cosine"}},
    )

    embeddings = model(embedding_texts)
    collection.upsert(
        ids=ids, documents=passages, embeddings=embeddings, metadatas=metadata
    )

    current_ids = set(ids)
    stale_ids = []
    for saved_id in collection.get(include=[])["ids"]:
        if saved_id not in current_ids:
            stale_ids.append(saved_id)
    if stale_ids:
        collection.delete(ids=stale_ids)

    return len(passages)


def retrieve_passages(question, top_k=3):
    """Search the study guides and return relevant passages with source details."""
    question = question.strip()
    if not question or top_k < 1:
        return []

    client = chromadb.PersistentClient(path=str(DATABASE_DIR))
    try:
        collection = client.get_collection(
            name=COLLECTION_NAME,
            embedding_function=DefaultEmbeddingFunction(),
        )
    except NotFoundError:
        raise RuntimeError("Build the database first: python -m tools.study_db build") from None

    passage_count = collection.count()
    if passage_count == 0:
        return []

    results = collection.query(
        query_texts=[question],
        n_results=min(top_k, passage_count),
    )

    passages = []
    for text, details in zip(results["documents"][0], results["metadatas"][0]):
        passages.append({"passage": text, **details})
    return passages


def main():
    if sys.argv[1:] == ["build"]:
        count = build_database()
        print(f"Saved {count} passages to {DATABASE_DIR.name}.")
        return

    question = " ".join(sys.argv[1:]) or input("Study question: ")
    passages = retrieve_passages(question)
    for number, result in enumerate(passages, start=1):
        print(f"\n{number}. {result['title']} (passage {result['chunk']})")
        print(result["passage"])


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError) as error:
        sys.exit(str(error))
