import numpy as np
import faiss
import google.generativeai as genai
import asyncio
import aioconsole
import os
from PyPDF2 import PdfReader
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

genai.configure(api_key=API_KEY)

PDF_PATH_FILE = "pdf_path.txt"

EMBED_MODEL = "models/text-embedding-004"
CHAT_MODEL = "gemini-2.5-flash"


def extract_text(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        content = page.extract_text()
        if content:
            text += content + "\n"
    return text


def chunk_text(text, chunk_size=500):
    words = text.split()
    return [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]


def embed(text_list):
    response = genai.embed_content(
        model=EMBED_MODEL,
        content=text_list,
        task_type="retrieval_document"
    )
    if isinstance(response, list):
        return np.array([r["embedding"] for r in response]).astype("float32")
    return np.array(response["embedding"]).astype("float32")


class VectorStore:
    def __init__(self, dim):
        self.index = faiss.IndexFlatL2(dim)
        self.chunks = []

    def add(self, embeddings, chunks):
        self.index.add(embeddings)
        self.chunks.extend(chunks)

    def search(self, query_emb, k=5):
        _, I = self.index.search(query_emb, k)
        return [self.chunks[i] for i in I[0]]


def generate_answer(query, context):
    prompt = f"""
Use ONLY the context below. If not found, reply "Not found in PDF".

Context:
{ "\n\n".join(context) }

Question: {query}

Answer:
"""
    model = genai.GenerativeModel(CHAT_MODEL)
    return model.generate_content(prompt).text


async def process_pdf(pdf_path):
    print("[+] Reading PDF...")
    text = await asyncio.to_thread(extract_text, pdf_path)

    print("[+] Chunking...")
    chunks = await asyncio.to_thread(chunk_text, text)

    print("[+] Embedding...")
    embeddings = await asyncio.to_thread(embed, chunks)

    store = VectorStore(embeddings.shape[1])
    await asyncio.to_thread(store.add, embeddings, chunks)

    print("[+] Ready! Ask questions.\n")
    return store


async def interactive_qa(store):
    while True:
        query = await aioconsole.ainput("Your question: ")

        if query.lower() in ["exit", "quit"]:
            break
        elif query.lower() == 'new':
            await main()
            break

        q_emb = await asyncio.to_thread(embed, [query])
        context = await asyncio.to_thread(store.search, q_emb.reshape(1, -1), 5)
        answer = await asyncio.to_thread(generate_answer, query, context)

        print("\n--- ANSWER ---")
        print(answer)
        print("--------------\n")


async def main():
    print("Waiting for PDF upload...")

    while True:
        if not os.path.exists(PDF_PATH_FILE):
            await asyncio.sleep(1)
            continue

        with open(PDF_PATH_FILE) as f:
            pdf_path = f.read().strip()

        if not os.path.exists(pdf_path):
            print("Uploaded path does not exist yet. Waiting...")
            await asyncio.sleep(1)
            continue

        print(f"Found uploaded PDF: {pdf_path}")

        store = await process_pdf(pdf_path)

        # After processing, delete pdf_path.txt, NOT the PDF itself
        os.remove(PDF_PATH_FILE)

        await interactive_qa(store)


if __name__ == "__main__":
    asyncio.run(main())
