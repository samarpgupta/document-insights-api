from fastapi import FastAPI
import asyncio
from app.routes import documents, users
from app.services.worker import process_documents
from app.db import documents_collection

app = FastAPI()

app.include_router(documents.router)
app.include_router(users.router)

@app.on_event("startup")
async def startup():
    asyncio.create_task(process_documents())

    await documents_collection.create_index(
        [("user_id", 1), ("content_hash", 1)],
        unique=True
    )


@app.get("/health")
async def health():
    return {"status": "ok"}