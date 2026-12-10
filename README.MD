# 📄 PDF Resume Intelligence – RAG-Based Question Answering System

A Retrieval-Augmented Generation (RAG) application that allows users to upload PDF resumes and interactively ask questions about their contents using semantic search and Google's Gemini AI.

The application extracts text from PDF documents, converts it into embeddings, stores them in a FAISS vector index, and retrieves relevant information to generate context-aware answers.

---

## 🚀 Features

- **PDF Upload API:** Upload PDF resumes through a Flask REST API.
- **Text Extraction:** Extract readable text from PDF documents using PyPDF2.
- **Text Chunking:** Split extracted text into manageable chunks for semantic retrieval.
- **Vector Embeddings:** Generate embeddings using Google's Gemini embedding models.
- **Semantic Search:** Retrieve relevant document chunks using FAISS.
- **AI-Powered Q&A:** Generate contextual answers using Gemini 2.5 Flash.
- **Interactive CLI:** Ask multiple questions about uploaded resumes.
- **Dynamic Document Processing:** Upload and process new PDFs without restarting the application.

---

## 🏗️ Architecture

```text
                User
                 |
                 v
          Flask Upload API
                 |
                 v
          PDF Upload Storage
                 |
                 v
          PDF Text Extraction
                 |
                 v
             Chunking
                 |
                 v
         Gemini Embeddings
                 |
                 v
          FAISS Vector Index
                 |
          User's Question
                 |
                 v
         Query Embedding
                 |
                 v
         Semantic Retrieval
                 |
                 v
          Relevant Context
                 |
                 v
         Gemini 2.5 Flash
                 |
                 v
           Final Answer
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Flask | PDF upload REST API |
| PyPDF2 | PDF text extraction |
| Google Gemini API | Embeddings and answer generation |
| FAISS | Vector similarity search |
| NumPy | Numerical and embedding operations |
| Asyncio | Asynchronous application workflow |
| python-dotenv | Environment variable management |
| aioconsole | Interactive asynchronous terminal input |

---

## 📁 Project Structure

```text
pdf-resume-rag/
│
├── app.py                 # Flask PDF upload API
├── main.py                # RAG processing and Q&A pipeline
├── .env                   # Google API credentials
├── pdf_path.txt            # Uploaded PDF path notification
├── uploads/                # Uploaded PDF documents
├── requirements.txt         # Python dependencies
├── .gitignore
└── README.md
```

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/pdf-resume-rag.git
cd pdf-resume-rag
```

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
```

Activate it:

**Linux/macOS**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install flask werkzeug numpy faiss-cpu google-generativeai python-dotenv PyPDF2 aioconsole
```

### 4. Configure API Credentials

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
```

Obtain an API key from Google AI Studio.

---

## ▶️ Running the Application

The application uses two Python processes.

### Terminal 1: Start Flask API

```bash
python app.py
```

The API will be available at:

```text
http://127.0.0.1:8080
```

### Terminal 2: Start the RAG Pipeline

```bash
python main.py
```

The application waits for a PDF upload.

---

## 📤 Uploading a PDF

Use Postman, Thunder Client, or curl.

### API Endpoint

```http
POST /api/pdf_details
```

### Request URL

```text
http://127.0.0.1:8080/api/pdf_details
```

### Request Body

Content-Type: `multipart/form-data`

| Key | Type | Value |
|---|---|---|
| file | File | Resume PDF |

### Example using curl

```bash
curl -X POST \
  http://127.0.0.1:8080/api/pdf_details \
  -F "file=@resume.pdf"
```

### Successful Response

```json
{
  "message": "File uploaded successfully",
  "filename": "resume.pdf",
  "saved_path": "/path/to/uploads/resume.pdf"
}
```

---

## 💬 Asking Questions

After uploading a PDF, the RAG pipeline automatically detects the document and processes it.

Example:

```text
[+] Reading PDF...
[+] Chunking...
[+] Generating embeddings...
[+] FAISS index ready!
[+] Ready! Ask questions.
```

Ask questions interactively:

```text
Your question: What programming languages does the candidate know?
```

```text
Your question: How many years of experience does the candidate have?
```

```text
Your question: What projects has the candidate worked on?
```

```text
Your question: What is the candidate's educational qualification?
```

### Exit Commands

```text
quit
```

Exit the application.

```text
new
```

Return to waiting for another PDF upload.

---

## 🧠 How RAG Works

1. **Document Ingestion:** The uploaded PDF is saved locally.
2. **Text Extraction:** Text is extracted from each PDF page.
3. **Chunking:** Extracted text is split into smaller chunks.
4. **Embedding Generation:** Each chunk is transformed into a numerical vector.
5. **Indexing:** Vectors are stored in a FAISS similarity index.
6. **Query Processing:** User questions are converted into embeddings.
7. **Retrieval:** The closest document chunks are retrieved.
8. **Generation:** Gemini generates an answer using retrieved context.

---

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| GOOGLE_API_KEY | Google Gemini API key |

Never commit API credentials to version control.

---

## ⚠️ Limitations

- Scanned PDFs without embedded text require OCR.
- Answer quality depends on extracted text and retrieved context.
- Embedding and generation requests require internet connectivity and valid API access.
- FAISS index is maintained in memory and is not persisted between processing sessions.
- The current implementation is designed for local experimentation and development.
- Large documents may require batching, rate-limit handling, and optimized chunking.

---

## 🔮 Future Improvements

- Resume information extraction into structured JSON.
- Candidate skill and experience summarization.
- Multiple resume comparison.
- Persistent FAISS storage.
- OCR support for scanned resumes.
- Batch processing and embedding caching.
- Frontend dashboard for uploading and querying resumes.
- Authentication and secure document management.
- Deployment using Docker and cloud infrastructure.

---

## 🤝 Contributing

Contributions, suggestions, and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Commit your changes.
4. Submit a pull request.

---

## 📜 License

This project is intended for educational and experimental purposes. Add an appropriate license before distributing or publishing it.

---

**Built with Python, Flask, FAISS, and Google Gemini.**
