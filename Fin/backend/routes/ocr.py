from fastapi import APIRouter, UploadFile, File, HTTPException
from ..services import ocr_service

router = APIRouter(
    prefix="/ocr",
    tags=["ocr"],
)

@router.post("/parse-ccb")
async def parse_ccb(file: UploadFile = File(...)):
    """
    Upload a CCB (PDF/Image) and get extracted data.
    """
    try:
        # In a real app, we would save the file and pass the path.
        # Here we just pass the filename to the mock service.
        result = ocr_service.parse_ccb_document(file.filename)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
