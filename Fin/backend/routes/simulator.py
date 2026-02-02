from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..services import calculator

router = APIRouter(
    prefix="/simulator",
    tags=["simulator"],
)

class SimulationRequest(BaseModel):
    investment_amount: float
    days: int
    bank_rate_monthly: float
    supplier_discount_percent: float

@router.post("/opportunity-cost")
def calculate_opportunity_cost(request: SimulationRequest):
    """
    Calculate whether to take a loan to pay cash with discount, or pay in installments.
    """
    try:
        result = calculator.calculate_opportunity_cost(
            investment_amount=request.investment_amount,
            days=request.days,
            bank_rate_monthly=request.bank_rate_monthly,
            supplier_discount_percent=request.supplier_discount_percent
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
