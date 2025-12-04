from models.calculator import CalculatorInput

class EmissionCalculator:
    # Emission Factors (kg CO2e per unit)
    FACTORS = {
        "electricity": 0.82, # kg CO2/kWh (India Grid Average)
        "lpg": 2.98,         # kg CO2/kg
        "petrol": 2.31,      # kg CO2/L
        "diesel": 2.68,      # kg CO2/L
        
        # Transport (per km per passenger)
        "car_petrol": 0.17,
        "car_diesel": 0.17,
        "bike": 0.08,
        "bus": 0.09,
        "metro": 0.03,
        "train": 0.04,
        "flight": 0.25, # Short haul average
        
        # Food (per meal/unit)
        "veg_meal": 0.5,     # Approx
        "nonveg_meal": 2.5,  # Approx (Chicken/Mutton avg)
        "milk": 3.0,         # kg CO2/litre (high due to methane)
        "packaged_food": 2.0,# kg CO2/kg (processing + packaging)
        "beverages": 0.5     # kg CO2/litre
    }

    @staticmethod
    def calculate_comprehensive(data: CalculatorInput) -> dict:
        results = {
            "total_co2e": 0.0,
            "breakdown": {}
        }
        
        # 1. Electricity
        if data.electricity:
            # If kWh is provided, use it. Else estimate from bill amount (approx Rs. 8/kWh)
            kwh = data.electricity.kwh
            if kwh == 0 and data.electricity.bill_amount > 0:
                kwh = data.electricity.bill_amount / 8.0 
            
            co2 = kwh * EmissionCalculator.FACTORS["electricity"]
            results["breakdown"]["electricity"] = co2
            results["total_co2e"] += co2

        # 2. LPG
        if data.lpg:
            kg = data.lpg.kg
            if kg == 0 and data.lpg.cylinders > 0:
                kg = data.lpg.cylinders * 14.2
            
            co2 = kg * EmissionCalculator.FACTORS["lpg"]
            results["breakdown"]["lpg"] = co2
            results["total_co2e"] += co2

        # 3. Transport
        if data.transport:
            dist = data.transport.distance_km
            mode = data.transport.mode
            passengers = max(1, data.transport.passengers)
            
            factor = EmissionCalculator.FACTORS.get(mode, 0.15)
            
            # If fuel efficiency is provided, calculate fuel used
            if data.transport.fuel_efficiency > 0:
                fuel_needed = dist / data.transport.fuel_efficiency
                # Assume petrol if not specified or generic car
                fuel_factor = EmissionCalculator.FACTORS["petrol"] if "diesel" not in mode else EmissionCalculator.FACTORS["diesel"]
                co2 = (fuel_needed * fuel_factor) / passengers
            else:
                co2 = (dist * factor) / passengers
                
            results["breakdown"]["transport"] = co2
            results["total_co2e"] += co2

        # 4. Food
        if data.food:
            f = data.food
            co2 = (f.veg_meals * EmissionCalculator.FACTORS["veg_meal"]) + \
                  (f.nonveg_meals * EmissionCalculator.FACTORS["nonveg_meal"]) + \
                  (f.milk_litre * EmissionCalculator.FACTORS["milk"]) + \
                  (f.packaged_food_kg * EmissionCalculator.FACTORS["packaged_food"]) + \
                  (f.beverages_litre * EmissionCalculator.FACTORS["beverages"])
            
            results["breakdown"]["food"] = co2
            results["total_co2e"] += co2

        return results

    @staticmethod
    def calculate(category: str, value: float) -> float:
        # Legacy method for backward compatibility
        category = category.lower()
        factor = EmissionCalculator.FACTORS.get(category, 0)
        return value * factor
