import hashlib
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from app.db import documents_collection
from app.models import DocumentStatus
from app.services.redis_service import (
    get_active_jobs,
    increment_jobs,
    get_cache,
    set_cache
)
from app.config import MAX_ACTIVE_JOBS


def hash_content(content: str):
    return hashlib.sha256(content.encode()).hexdigest()


# async def create_document(data):
#     user_id = data["user_id"]
#     content = data["content"]
#
#     content_hash = hash_content(content)
#
#     existing_doc = await documents_collection.find_one({
#         "user_id": user_id,
#         "content_hash": content_hash
#     })
#     if existing_doc:
#         return (
#             str(existing_doc["_id"]),
#             existing_doc["status"],
#             existing_doc.get("summary")
#         )
#
#     active_jobs = await get_active_jobs(user_id)
#     if active_jobs >= MAX_ACTIVE_JOBS:
#         raise Exception("RATE_LIMIT")
#
#     # Check cache
#     cached = await get_cache(content_hash)
#     if cached:
#         doc = {
#             "user_id": user_id,
#             "title": data["title"],
#             "content": data["content"],
#             "content_hash": content_hash,
#             "status": DocumentStatus.COMPLETED,
#             "summary": cached
#         }
#         result = await documents_collection.insert_one(doc)
#         return str(result.inserted_id), "completed"
#
#     # Insert queued doc
#     doc = {
#         "user_id": user_id,
#         "title": data["title"],
#         "content": data["content"],
#         "content_hash": content_hash,
#         "status": DocumentStatus.QUEUED,
#         "summary": None
#     }
#
#     result = await documents_collection.insert_one(doc)
#     await increment_jobs(user_id)
#
#     return str(result.inserted_id), "queued"

async def create_document(data):
    user_id = data["user_id"]
    content = data["content"]

    content_hash = hash_content(content)

    # ✅ 1. Check existing document (avoid duplicates)
    existing_doc = await documents_collection.find_one({
        "user_id": user_id,
        "content_hash": content_hash
    })

    if existing_doc:
        return (
            str(existing_doc["_id"]),
            existing_doc["status"],
            existing_doc.get("summary")
        )

    # ✅ 2. Rate limiting
    active_jobs = await get_active_jobs(user_id)
    if active_jobs >= MAX_ACTIVE_JOBS:
        raise Exception("RATE_LIMIT")

    # ✅ 3. Insert new document
    doc = {
        "user_id": user_id,
        "title": data["title"],
        "content": content,
        "content_hash": content_hash,
        "status": DocumentStatus.QUEUED,
        "summary": None
    }

    try:
        result = await documents_collection.insert_one(doc)
    except DuplicateKeyError:
        # ✅ Handle race condition
        existing_doc = await documents_collection.find_one({
            "user_id": user_id,
            "content_hash": content_hash
        })
        return (
            str(existing_doc["_id"]),
            existing_doc["status"],
            existing_doc.get("summary")
        )

    await increment_jobs(user_id)

    return str(result.inserted_id), "queued", None


async def get_document(doc_id):
    doc = await documents_collection.find_one({"_id": ObjectId(doc_id)})
    if not doc:
        return None
    doc["id"] = str(doc["_id"])
    del doc["_id"]
    return doc

