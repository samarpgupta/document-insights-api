from fastapi import APIRouter, HTTPException
from app.schemas import DocumentCreate
from app.services.document_service import create_document, get_document

router = APIRouter()


# @router.post("/documents")
# async def create_doc(payload: DocumentCreate):
#     try:
#         doc_id, status = await create_document(payload.dict())
#         return {"document_id": doc_id, "status": status}
#     except Exception as e:
#         if str(e) == "RATE_LIMIT":
#             raise HTTPException(status_code=429, detail="Too many active jobs")
#         raise

@router.post("/documents")
async def create_doc(payload: DocumentCreate):
    try:
        doc_id, status, summary = await create_document(payload.dict())

        response = {
            "document_id": doc_id,
            "status": status
        }

        # ✅ return summary if already exists
        if summary:
            response["summary"] = summary

        return response

    except Exception as e:
        if str(e) == "RATE_LIMIT":
            raise HTTPException(status_code=429, detail="Too many active jobs")
        raise


@router.get("/documents/{doc_id}")
async def get_doc(doc_id: str):
    doc = await get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Not found")
    return doc

