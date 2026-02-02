def parse_ccb_document(file_path: str) -> dict:
    """
    Mock OCR service to read CCB documents.
    In a real implementation, this would use Tesseract or Cloud Vision API.
    """
    # Mock return
    return {
        "extracted_data": {
            "contract_number": "123456/2025",
            "bank_name": "BANCO MOCK",
            "amount": 100000.00,
            "rate": "CDI + 2.5%",
            "due_date": "2026-12-31"
        },
        "confidence_score": 0.95,
        "status": "success"
    }
