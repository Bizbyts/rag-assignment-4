
"""
RAG pipeline:
1. Convert the question into an embedding.
2. Retrieve the top 3 relevant chunks from Astra DB.
3. Generate an answer using Groq.
4. Return the answer and source filenames.
"""

from pathlib import Path
import os

from dotenv import load_dotenv
from astrapy import DataAPIClient
from sentence_transformers import SentenceTransformer
from groq import Groq

BASE_DIR = Path(__file__).resolve().parent

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "course_docs"
GROQ_MODEL = "openai/gpt-oss-120b"

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Load the embedding model once
embedding_model = SentenceTransformer(MODEL_NAME)


def get_collection():
    """Connect to Astra DB and return the collection."""

    endpoint = os.getenv("ASTRA_DB_API_ENDPOINT")
    token = os.getenv("ASTRA_DB_APPLICATION_TOKEN")

    if not endpoint or not token:
        raise ValueError("Astra DB credentials are missing from .env")

    client = DataAPIClient(token)
    database = client.get_database(endpoint)

    return database.get_collection(COLLECTION_NAME)


def retrieve_documents(question):
    """Retrieve the three most relevant chunks from Astra DB."""

    question_vector = embedding_model.encode(question).tolist()

    collection = get_collection()

    results = collection.find(
        sort={"$vector": question_vector},
        limit=3,
    )

    documents = list(results)

    return documents


def generate_answer(question, documents):
    """Generate an answer using the retrieved document context and Groq."""

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from .env")

    if not documents:
        return (
            "I could not find relevant information in the available documents.",
            [],
        )

    # Prepare context from retrieved chunks
    context_parts = []
    sources = []

    for document in documents:
        source = document.get("source", "Unknown")
        text = document.get("text", "")

        context_parts.append(
            f"Source: {source}\nContent: {text}"
        )

        if source not in sources:
            sources.append(source)

    context = "\n\n".join(context_parts)

    # Connect to Groq
    groq_client = Groq(api_key=api_key)

    response = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a university document question-answering assistant. "
                    "Answer the user's question using ONLY the provided context. "
                    "Do not invent facts or use outside knowledge. "
                    "If the answer is not available in the context, clearly say "
                    "that the information is not available in the provided documents. "
                    "Give clear and simple answers."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Context:\n{context}\n\n"
                    f"Question: {question}\n\n"
                    "Answer based only on the context above."
                ),
            },
        ],
    )

    answer = response.choices[0].message.content

    return answer, sources


def answer_question(question):
    """Main function called by the Flask application."""

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    documents = retrieve_documents(question)

    answer, sources = generate_answer(question, documents)

    return {
        "answer": answer,
        "sources": sources,
    }


# Allow testing this file independently
if __name__ == "__main__":

    question = input("Enter your question: ").strip()

    if not question:
        print("Please enter a question.")
    else:
        result = answer_question(question)

        print("\nANSWER:")
        print(result["answer"])

        print("\nSOURCES:")
        for source in result["sources"]:
            print("-", source)
