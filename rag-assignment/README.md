# UOL RAG Chatbot – Assignment 04

**The University of Lahore**  
**Subject:** Artificial Intelligence  
**Assignment:** RAG Chatbot with Flask and PythonAnywhere Deployment  
**Semester:** 5

## 1. Project Description

This project is a Retrieval-Augmented Generation (RAG) chatbot developed using Python, Flask, Astra DB, Sentence Transformers, and Groq.

The chatbot answers questions using information stored in university-related text documents. It retrieves relevant document chunks from Astra DB and uses the Groq LLM to generate answers based on the retrieved context.

## 2. Technologies Used

- Python
- Flask
- HTML, CSS, JavaScript
- Astra DB
- Sentence Transformers (all-MiniLM-L6-v2)
- Groq API (openai/gpt-oss-120b)
- Python Dotenv

## 3. Project Structure

```text
rag-assignment/
│
├── app.py
├── rag.py
├── ingest.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── data/
│   ├── university.txt
│   ├── library.txt
│   └── ai_notes.txt
│
├── templates/
│   └── index.html
│
└── screenshots/
```

## 4. Installation and Setup

### Step 1: Create a virtual environment

```bash
python -m venv .venv
```

### Step 2: Activate the environment

For Windows:

```powershell
.venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file in the project directory and add:

```env
ASTRA_DB_API_ENDPOINT=your_astra_database_endpoint
ASTRA_DB_APPLICATION_TOKEN=your_astra_application_token
GROQ_API_KEY=your_groq_api_key
```

Replace the example values with your actual credentials.

**Never share your real API keys or upload your `.env` file.**

## 5. Document Ingestion

The project uses three text documents:

- university.txt
- library.txt
- ai_notes.txt

The `ingest.py` file processes the documents, creates text chunks, generates embeddings, and stores the information in the Astra DB collection named `course_docs`.

To ingest documents for a fresh database, run:

```bash
python ingest.py
```

The existing Astra DB collection can be reused for this assignment.

## 6. Running the Chatbot

Start the Flask application:

```bash
python app.py
```

Open the following address in your browser:

http://127.0.0.1:5000

Enter a question in the chatbot and click the Ask button.

## 7. System Workflow

1. The user enters a question through the HTML interface.
2. JavaScript sends the question to the Flask `/ask` API.
3. The question is converted into an embedding using all-MiniLM-L6-v2.
4. Astra DB retrieves the three most relevant document chunks.
5. The retrieved context and question are sent to Groq.
6. Groq generates an answer using the provided context.
7. Flask returns the answer and source filenames.
8. The webpage displays the answer and sources.

## 8. Testing

The chatbot was tested using the following questions:

1. What facilities are available at the university?
2. What services does the library provide?
3. What is artificial intelligence?
4. What is the capital of France?
5. Empty question validation.

The chatbot successfully answered document-related questions, indicated when unrelated information was unavailable, and rejected empty questions.

## 9. Deployment

The application is intended to be deployed on PythonAnywhere.

Deployment involves uploading the project, installing dependencies, configuring environment variables, setting up the Flask WSGI configuration, and reloading the web application.

The hosted application will be tested after deployment.

## 10. Security

- Real API keys are stored in `.env`.
- `.env` must not be included in the submission ZIP.
- `.env.example` contains placeholder credentials only.
- `.venv` and Python cache files are excluded from the submission.

## 11. Conclusion

This project demonstrates the implementation of a complete RAG-based chatbot. It combines document retrieval from Astra DB with answer generation through Groq and provides a web-based interface using Flask, HTML, CSS, and JavaScript.

The system helps users obtain answers from stored university-related documents while displaying the sources used for retrieval.