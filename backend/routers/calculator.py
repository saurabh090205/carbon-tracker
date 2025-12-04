from fastapi import APIRouter, Depends, HTTPException
from models.calculator import CalculatorInput
from services.calculator import EmissionCalculator
from auth import get_current_user

router = APIRouter(
    tags=["Calculator"]
)

@router.post("/calculate")
async def calculate_emissions(data: CalculatorInput, user: dict = Depends(get_current_user)):
    """
    Calculate emissions based on comprehensive input.
    Requires authentication (or mock user).
    """
    try:
        results = EmissionCalculator.calculate_comprehensive(data)
        return {
            "status": "success",
            "data": results,
            "meta": {
                "user_id": str(user.get("_id")),
                "input_summary": data.dict(exclude_none=True)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
