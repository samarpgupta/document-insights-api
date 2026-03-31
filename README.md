# Document Insights API

A backend service built using **FastAPI, MongoDB, and Redis** that accepts document text, processes it asynchronously, and returns structured summaries.

---

## Overview

This service allows users to:

* Submit text documents
* Process them asynchronously (simulated AI summarization)
* Retrieve processing status and results
* Avoid duplicate processing using content hashing
* Enforce per-user rate limiting

---

## Tech Stack

* **Python 3.11+**
* **FastAPI**
* **MongoDB** (document storage)
* **Redis** (rate limiting + caching)
* **Docker Compose**
* **Pytest + httpx (AsyncClient)** for testing

---

## Features

### 1. Asynchronous Processing

* Documents are queued and processed in the background
* Simulated delay (10–30 seconds)
* Status lifecycle:

  ```
  queued → processing → completed | failed
  ```

---

### 2. Per-User Rate Limiting

* Each user can have max **3 active jobs**
* Enforced using Redis
* Exceeding limit returns:

  ```
  HTTP 429 Too Many Requests
  ```

---

### 3. Content-Based Deduplication

* Documents are hashed using SHA256
* If same user submits identical content:

  * No new DB entry is created
  * Existing result is reused
* Ensures:

  * No duplicate processing
  * No duplicate storage

---

### 4. REST API Endpoints

#### ➤ Submit Document

```http
POST /documents
```

**Request**

```json
{
  "user_id": "user_1",
  "title": "My Doc",
  "content": "Some text..."
}
```

**Response**

```json
{
  "document_id": "abc123",
  "status": "queued"
}
```

---

#### Get Document Status

```http
GET /documents/{document_id}
```

**Response**

```json
{
  "id": "abc123",
  "status": "completed",
  "summary": "Summary..."
}
```

---

#### List User Documents

```http
GET /users/{user_id}/documents?page=1&page_size=10
```

---

#### Health Check

```http
GET /health
```

---

## System Design

### Workflow

1. User submits document
2. API:

   * Validates input
   * Checks deduplication (content hash)
   * Applies rate limiting
   * Stores document in MongoDB
3. Background worker:

   * Picks queued jobs
   * Processes (simulated AI)
   * Updates status + summary
4. User polls for result

---

### Data Model (MongoDB)

```json
{
  "_id": ObjectId,
  "user_id": "user_1",
  "title": "Doc",
  "content": "text...",
  "content_hash": "sha256...",
  "status": "queued | processing | completed | failed",
  "summary": "..."
}
```

---

### Indexing Strategy

* Unique index:

```bash
(user_id, content_hash)
```

Ensures:

* No duplicate documents per user
* Safe concurrent submissions

---

## Testing

### Approach

* Pure **unit tests with mocks**
* MongoDB and Redis are mocked
* No external dependencies required

### Tools

* `pytest`
* `pytest-asyncio`
* `httpx.AsyncClient`
* `unittest.mock`

### Run Tests

```bash
pytest -v
```

---

## Running the Application

### 1. Start services

```bash
docker-compose up --build
```

### 2. Access API

```
http://localhost:8000/docs
```

---

## ⚙️ Configuration

Environment-based configuration:

| Environment | Mongo Host | Redis Host |
| ----------- | ---------- | ---------- |
| Docker      | mongo      | redis      |
| Local       | localhost  | localhost  |


## Edge Cases Handled

* Duplicate submissions (same content)
* Concurrent duplicate requests (handled via unique index)
* Invalid ObjectId handling
* Rate limit violations
* Missing/invalid payloads

---

## What I Would Improve (Given More Time)

* Replace polling with event-driven system (Kafka / Celery)
* Add retry mechanism with exponential backoff
* Implement distributed locking (Redis locks)
* Add structured logging and tracing
* Add authentication & authorization
* Improve pagination with total counts
* Add CI/CD pipeline

---

## Key Design Decisions

* **MongoDB** chosen for flexible document storage
* **Redis** used for:

  * Rate limiting
  * Caching (if extended)
* **Content hashing** ensures idempotency
* **Async worker** simulates real-world background jobs


## Summary

This project demonstrates:

* Clean API design
* Async processing patterns
* Redis + Mongo integration
* Idempotent backend design
* Proper unit testing with mocks

---
