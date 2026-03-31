import asyncio
import random
from app.db import documents_collection
from app.models import DocumentStatus
from app.services.redis_service import decrement_jobs, set_cache


async def process_documents():
    while True:
        doc = await documents_collection.find_one_and_update(
            {"status": "queued"},
            {"$set": {"status": "processing"}},
        )

        if not doc:
            await asyncio.sleep(2)
            continue

        try:
            await asyncio.sleep(random.randint(10, 30))

            # 10% failure
            if random.random() < 0.1:
                raise Exception("Processing failed")

            summary = f"Summary of: {doc['content'][:50]}..."

            await documents_collection.update_one(
                {"_id": doc["_id"]},
                {"$set": {
                    "status": DocumentStatus.COMPLETED,
                    "summary": summary
                }}
            )

            await set_cache(doc["content_hash"], summary)

        except Exception:
            await documents_collection.update_one(
                {"_id": doc["_id"]},
                {"$set": {"status": DocumentStatus.FAILED}}
            )

        finally:
            await decrement_jobs(doc["user_id"])