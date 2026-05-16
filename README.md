# AI-Powered Incident Root Cause Analyzer

## Overview

AI-powered platform for production incident analysis using:

- Spring Boot
- FastAPI
- LangChain
- LangGraph
- ChromaDB
- Gemini AI

---

## Architecture

Spring Boot API
↓
Python FastAPI AI Engine
↓
LangGraph Workflow
↓
LangChain Tool + PromptTemplate
↓
ChromaDB Retrieval
↓
Gemini AI

---

## Features

- AI Root Cause Analysis
- Incident Summarization
- Multi-Agent Workflow
- RAG-style Retrieval
- ChromaDB Vector Store
- Dockerized AI Engine
- REST APIs

---

## Technologies Used

### Backend
- Java 17
- Spring Boot

### AI Engine
- Python
- FastAPI
- LangChain
- LangGraph
- ChromaDB

### AI Model
- Gemini 2.5 Flash

---

## APIs

### Spring Boot API

POST /incident/analyze

### Python AI API

POST /analyze

---

## Sample Request

```json
{
  "logs": "payment-service database timeout and JDBC pool exhaustion"
}
```

---

## Running AI Engine

```bash
docker build -t ai-engine .
```

```bash
docker run -p 8000:8000 -e GEMINI_API_KEY=YOUR_API_KEY ai-engine
```

---

## Swagger URLs

Python API:
http://localhost:8000/docs

Spring Boot API:
http://localhost:9999/swagger-ui/index.html

---

## Future Improvements

- Human-in-loop approval
- Streaming AI responses
- Advanced observability integration
- Real-time monitoring