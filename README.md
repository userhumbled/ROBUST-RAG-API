<div align="center">
  <h1>ROBUST RAG API</h1>


![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg)
![Gradio](https://img.shields.io/badge/Gradio-UI-ff9900.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

</div>

A modular, lightweight and effective Retrieval-Augmented Generation (RAG) backend API. This project makes use of effective but not complex methods to reach the RAG accuracy of NotebookLM, Gemini, ChatGPT, and popular chatbot integrations for data interactions from 4-5$ a months on VPS services.

It has everything from customizable output modes to multiple file type support, file chunking, vectorization, novel embedding, and vector search, nevertheless offering over 85% accuracy with small hardware requirements, all within a hosted FastAPI system.
## Demo
 [Video link](https://youtu.be/htjKGRF_SL8)

## Startup
1. Clone the repository:
```bash
git clone https://github.com/yourusername/rag-api.git
cd rag-api
```
2. Get your ngrok auth token and add it to **main.py**:
```bash
ngrok.set_auth_token("Token")
```
3.Run the application (API management and documentation are generated automatically):
```bash
main.py
```

## Architecture

```mermaid
graph TD;
    Client[Requesting client] -->|HTTP POST| API[FastAPI Backend];
    API --> Parser[Document Parser];
    Parser --> Chunks[Sliding Window Chunker];
    Chunks --> Embedder[Google / Local Embedding];
    Embedder --> VectorStore[Numpy Vector Store];
    VectorStore -->|Cosine Similarity| ContextPrompt[LLM Context prompt];
    ContextPrompt --> LLM[Gemini / OpenAI / OpenRouter];
    API --> LLM;
```


## Full workflow
1. **User input file** is sent through FastAPI. Supports 5 file types - `.md`, `.txt`, `.docx`, `.pdf`, direct text.
2. **Parser layer** gets all the information, without losing any point, paragraphing or so, in the plain text format. 
3. The text is then chunked, with *sliding window*. Divided text into 200 word + 50 overlap segments.
4. **Vector embedding** using Google embedding 01 or local model `all-MiniLM-L6-v2` in high dimension.
5. As for the situation, the vectors are stored in the local **numpy store**. Can be scaled or connected to external database.

6. User asks a question, System runs optimised *cosine similarity search* over vectors. Most relevant chunks are sent to LLM API with **Master Prompt**.
7. **LLM provider** and the Backend API provides an accurate response.


##  API Reference


<details>
<summary> Full usage examples:</summary>


In this demo, all requests are routed using **ngrok**


Run and get your base url: e.g. `https://1234-abcd.ngrok-free.dev`



---

### 1. Upload a Document


**HTTP Request:**
```http
POST [https://1234-abcd.ngrok-free.dev/upload](https://1234-abcd.ngrok-free.dev/upload)
Headers:
  ngrok-skip-browser-warning: "true"
Body:
  form-data
    file: [attached document.pdf]
```

**Python `requests` Example:**
```python
import requests

url = "[https://1234-abcd.ngrok-free.dev/upload](https://1234-abcd.ngrok-free.dev/upload)"
headers = {"ngrok-skip-browser-warning": "true"}
files = {"file": open("sample.pdf", "rb")}

response = requests.post(url, headers=headers, files=files)
print(response.json())
```

**Exact Output:**
```json
{
  "message": "Success 24 ta chunks"
}
```

---

### 2. Chat with the Document
Ask questions against the documents stored in memory.

**HTTP Request:**
```http
POST [https://1234-abcd.ngrok-free.dev/chat](https://1234-abcd.ngrok-free.dev/chat)
Headers:
  Content-Type: "application/json"
  ngrok-skip-browser-warning: "true"
Body (JSON):
{
  "question": "What is the main topic of the document?",
  "master_prompt": "You are a highly analytical assistant. Do not use formatting."
}
```

**cURL Example:**
```bash
curl -X POST "[https://1234-abcd.ngrok-free.dev/chat](https://1234-abcd.ngrok-free.dev/chat)" \
  -H "Content-Type: application/json" \
  -H "ngrok-skip-browser-warning: true" \
  -d '{"question": "What is the main topic?", "master_prompt": ""}'
```

**Exact Output:**
```json
{
  "answer": "The document primarily discusses the implementation of Retrieval-Augmented Generation.",
  "confidence": 0.92,
  "citations": [
    {
      "page": "1",
      "source": "sample.pdf",
      "score": 0.92
    }
  ]
}
```

---

### 3. Clear AI Memory
Deletes all the chat history and vectrised documents.

**HTTP Request:**
```http
POST [https://1234-abcd.ngrok-free.dev/clear_docs](https://1234-abcd.ngrok-free.dev/clear_docs)
Headers:
  ngrok-skip-browser-warning: "true"
```

**Javascript `fetch` Example:**
```javascript
await fetch("[https://1234-abcd.ngrok-free.dev/clear_docs](https://1234-abcd.ngrok-free.dev/clear_docs)", {
    method: "POST",
    headers: { "ngrok-skip-browser-warning": "true" }
});
```

**Exact Output:**
```json
{
  "message": "Documents cleared"
}
```

</details>
</details>

## Scalability
The current system itself can sustain high-accuracy loads of about 500-800 requests a day even inside $4-$5/month VPS services. LLM costs are excluded since the system's purpose is RAG and vectorization.

## Debugging

The backed saves logs and part of the data vectors for debudding
- **`vector_chunks_visible.txt`**: Chunked text before vectorizing
- **`vector_metadata_visible.json`**: Metadate of each chunk
- **Terminal Logs**: Live LOG of events inside Backend API
