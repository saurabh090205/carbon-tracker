from pydantic import BaseModel
from typing import Optional

class ElectricityInput(BaseModel):
    kwh: float = 0
    bill_amount: float = 0
    provider: Optional[str] = None
    meter_number: Optional[str] = None
    bill_month: Optional[str] = None

class LPGInput(BaseModel):
    kg: float = 0
    cylinders: float = 0
    provider: Optional[str] = None
    connection_number: Optional[str] = None

class TransportInput(BaseModel):
    distance_km: float = 0
    mode: str = "car_petrol" # car_petrol, car_diesel, bike, bus, metro, train, flight
    vehicle_type: Optional[str] = None
    passengers: int = 1
    fuel_efficiency: float = 0 # Optional

class FoodInput(BaseModel):
    veg_meals: int = 0
    nonveg_meals: int = 0
    milk_litre: float = 0
    packaged_food_kg: float = 0
    beverages_litre: float = 0

class CalculatorInput(BaseModel):
    electricity: Optional[ElectricityInput] = None
    lpg: Optional[LPGInput] = None
    transport: Optional[TransportInput] = None
    food: Optional[FoodInput] = None
