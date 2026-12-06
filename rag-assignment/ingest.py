"""
Read text files, split them into overlapping chunks, create embeddings,
and store the chunks in Astra DB.
"""
import hashlib
from pathlib import Path

from dotenv import load_dotenv
import os
from astrapy import DataAPIClient
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_SIZE = 150
OVERLAP = 20
COLLECTION_NAME = "course_docs"


def split_into_chunks(text, chunk_size=CHUNK_SIZE, overlap=OVERLAP):
    """Split text by words; consecutive chunks share the overlap words."""
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk_words = words[start:end]
        if chunk_words:
            chunks.append(" ".join(chunk_words))
        if end >= len(words):
            break
        start = end - overlap

    return chunks


def connect_to_collection():
    load_dotenv(BASE_DIR / ".env")
    endpoint = os.getenv("ASTRA_DB_API_ENDPOINT")
    token = os.getenv("ASTRA_DB_APPLICATION_TOKEN")

    if not endpoint or not token:
        raise ValueError(
            "Astra credentials are missing. Add the endpoint and token to your .env file."
        )

    client = DataAPIClient(token)
    database = client.get_database(endpoint)
    return database.get_collection(COLLECTION_NAME)


def main():
    print("Loading embedding model. The first run may download it...")
    model = SentenceTransformer(MODEL_NAME)
    collection = connect_to_collection()

    text_files = sorted(DATA_DIR.glob("*.txt"))
    if len(text_files) < 3:
        raise ValueError("Please put at least three .txt files inside the data folder.")

    inserted_count = 0
    skipped_count = 0

    for file_path in text_files:
        text = file_path.read_text(encoding="utf-8")
        chunks = split_into_chunks(text)

        for chunk_number, chunk in enumerate(chunks, start=1):
            # Stable ID prevents duplicate records when this script is rerun.
            unique_text = f"{file_path.name}|{chunk_number}|{chunk}"
            document_id = hashlib.sha256(unique_text.encode("utf-8")).hexdigest()

            existing = collection.find_one({"_id": document_id})
            if existing:
                skipped_count += 1
                continue

            vector = model.encode(chunk).tolist()
            document = {
                "_id": document_id,
                "text": chunk,
                "source": file_path.name,
                "chunk_number": chunk_number,
                "$vector": vector,
            }
            collection.insert_one(document)
            inserted_count += 1
            print(f"Stored: {file_path.name} - chunk {chunk_number}")

    print("\nIngestion completed.")
    print(f"New records inserted: {inserted_count}")
    print(f"Existing records skipped: {skipped_count}")


if __name__ == "__main__":
    main()
