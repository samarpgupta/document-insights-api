from fastapi import APIRouter
from app.db import documents_collection

router = APIRouter()


@router.get("/users/{user_id}/documents")
async def list_docs(user_id: str, page: int = 1, page_size: int = 10, status: str | None = None):
    query = {"user_id": user_id}
    if status:
        query["status"] = status

    cursor = documents_collection.find(query).skip((page-1)*page_size).limit(page_size)

    docs = []
    async for doc in cursor:
        doc["id"] = str(doc["_id"])
        del doc["_id"]
        docs.append(doc)

    return docs

