from fastapi import APIRouter, HTTPException, Depends, Body
from models.emission import EmissionCreate, EmissionResponse, EmissionInDB
from database import get_database
from services.calculator import EmissionCalculator
from auth import create_access_token, get_current_user

router = APIRouter()

@router.post("/", response_model=EmissionResponse)
async def add_emission(emission: EmissionCreate, current_user: dict = Depends(get_current_user)):
    db = await get_database()
    
    if emission.co2e is not None:
        co2e = emission.co2e
    else:
        # Try to use sub_type as category for calculation if main category doesn't match
        calc_category = emission.sub_type if emission.sub_type else emission.category
        co2e = EmissionCalculator.calculate(calc_category, emission.value)
    
    emission_dict = emission.dict()
    emission_dict["user_id"] = str(current_user["_id"])
    emission_dict["co2e"] = co2e
    
    new_emission = await db.emissions.insert_one(emission_dict)
    created_emission = await db.emissions.find_one({"_id": new_emission.inserted_id})
    
    created_emission["id"] = str(created_emission["_id"])
    return created_emission

@router.get("/", response_model=list[EmissionResponse])
async def get_emissions(current_user: dict = Depends(get_current_user)):
    db = await get_database()
    emissions = await db.emissions.find({"user_id": str(current_user["_id"])}).to_list(1000)
    for e in emissions:
        e["id"] = str(e["_id"])
    return emissions
