import os
import asyncio
import numpy as np
import faiss
import google.generativeai as genai
import aioconsole

from dotenv import load_dotenv
from PyPDF2 import PdfReader


# ---------------- CONFIG ----------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_PATH_FILE = os.path.join(BASE_DIR, "pdf_path.txt")

load_dotenv(os.path.join(BASE_DIR, ".env"))

API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    raise RuntimeError("GOOGLE_API_KEY missing in .env file")

genai.configure(api_key=API_KEY)

EMBED_MODEL = "models/gemini-embedding-001"
CHAT_MODEL = "gemini-2.5-flash"


# ---------------- PDF EXTRACTION ----------------

def extract_text(file_path):
    reader = PdfReader(file_path)

    text = []

    for page in reader.pages:
        content = page.extract_text()

        if content:
            text.append(content)

    return "\n".join(text)


# ---------------- CHUNKING ----------------

def chunk_text(text, chunk_size=500):
    words = text.split()

    if not words:
        return []

    return [
        " ".join(words[i:i + chunk_size])
        for i in range(0, len(words), chunk_size)
    ]


# ---------------- EMBEDDINGS ----------------

def embed(text_list, task_type="retrieval_document"):

    response = genai.embed_content(
        model=EMBED_MODEL,
        content=text_list,
        task_type=task_type
    )

    # Handle possible SDK response formats
    if isinstance(response, dict):

        if "embeddings" in response:
            embeddings = response["embeddings"]

        elif "embedding" in response:
            embeddings = response["embedding"]

        else:
            raise ValueError(
                f"Unexpected embedding response: {response}"
            )

    else:
        embeddings = response

    # Single embedding response
    if isinstance(embeddings, dict):
        embeddings = embeddings["values"]

    # Batch embedding response
    if isinstance(embeddings, list) and embeddings:
        if isinstance(embeddings[0], dict):
            embeddings = [
                item.get("values", item.get("embedding"))
                for item in embeddings
            ]

    array = np.asarray(embeddings, dtype=np.float32)

    if array.ndim == 1:
        array = array.reshape(1, -1)

    return array


# ---------------- VECTOR STORE ----------------

class VectorStore:

    def __init__(self, dim):
        self.index = faiss.IndexFlatL2(dim)
        self.chunks = []

    def add(self, embeddings, chunks):

        if len(embeddings) != len(chunks):
            raise ValueError("Embedding/chunk count mismatch")

        self.index.add(embeddings)
        self.chunks.extend(chunks)

    def search(self, query_emb, k=5):

        if self.index.ntotal == 0:
            return []

        k = min(k, self.index.ntotal)

        _, indices = self.index.search(query_emb, k)

        return [
            self.chunks[i]
            for i in indices[0]
            if 0 <= i < len(self.chunks)
        ]


# ---------------- GEMINI ANSWER ----------------

def generate_answer(query, context):

    prompt = f"""
You are a helpful document question-answering assistant.

Answer using ONLY the supplied document context.

If the answer is not present, say:
Not found in PDF.

Context:
{chr(10).join(context)}

Question:
{query}

Answer:
"""

    model = genai.GenerativeModel(CHAT_MODEL)

    response = model.generate_content(prompt)

    return response.text


# ---------------- PROCESS PDF ----------------

async def process_pdf(pdf_path):

    print("\n[+] Reading PDF...")

    text = await asyncio.to_thread(
        extract_text,
        pdf_path
    )

    if not text.strip():
        raise ValueError(
            "PDF contains no extractable text. "
            "It may be scanned; OCR is required."
        )

    print("[+] Chunking...")

    chunks = await asyncio.to_thread(
        chunk_text,
        text
    )

    if not chunks:
        raise ValueError("No chunks generated")

    print(f"[+] Generated {len(chunks)} chunks")

    print("[+] Generating embeddings...")

    embeddings = await asyncio.to_thread(
        embed,
        chunks,
        "retrieval_document"
    )

    store = VectorStore(embeddings.shape[1])

    await asyncio.to_thread(
        store.add,
        embeddings,
        chunks
    )

    print("[+] FAISS index ready!")

    return store


# ---------------- INTERACTIVE Q&A ----------------

async def interactive_qa(store):

    while True:

        query = await aioconsole.ainput(
            "\nYour question (new/quit): "
        )

        query = query.strip()

        if query.lower() in ("quit", "exit"):
            print("Exiting application.")
            return "quit"

        if query.lower() == "new":
            print("Upload another PDF using Thunder Client.")
            return "new"

        if not query:
            continue

        try:

            query_embedding = await asyncio.to_thread(
                embed,
                [query],
                "retrieval_query"
            )

            context = await asyncio.to_thread(
                store.search,
                query_embedding,
                5
            )

            answer = await asyncio.to_thread(
                generate_answer,
                query,
                context
            )

            print("\n--------- ANSWER ---------")
            print(answer)
            print("--------------------------")

        except Exception as e:
            print(f"[ERROR] Query failed: {e}")


# ---------------- WAIT FOR UPLOAD ----------------

async def wait_for_upload():

    print("\nWaiting for PDF upload through Flask API...")

    while True:

        if os.path.exists(PDF_PATH_FILE):

            try:

                with open(
                    PDF_PATH_FILE,
                    "r",
                    encoding="utf-8"
                ) as f:
                    pdf_path = f.read().strip()

                # Remove notification after reading it
                os.remove(PDF_PATH_FILE)

                if pdf_path and os.path.isfile(pdf_path):
                    return pdf_path

                print("[!] Uploaded PDF path is invalid.")

            except FileNotFoundError:
                pass

        await asyncio.sleep(1)


# ---------------- MAIN ----------------

async def main():

    while True:

        pdf_path = await wait_for_upload()

        print(f"\n[+] PDF detected: {pdf_path}")

        try:

            store = await process_pdf(pdf_path)

            print("\n[+] Ready! Ask questions.")

            result = await interactive_qa(store)

            if result == "quit":
                break

        except Exception as e:

            print(f"\n[ERROR] PDF processing failed: {e}")
            print("Waiting for another upload...")


if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nApplication stopped.")
