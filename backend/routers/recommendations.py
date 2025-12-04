from fastapi import APIRouter, Depends
from database import get_database
from auth import get_current_user

router = APIRouter()

@router.get("/")
async def get_recommendations(current_user: dict = Depends(get_current_user)):
    db = await get_database()
    
    # Fetch user's recent emissions
    pipeline = [
        {"$match": {"user_id": str(current_user["_id"])}},
        {"$group": {"_id": "$category", "total": {"$sum": "$co2e"}}}
    ]
    
    emissions_by_category = await db.emissions.aggregate(pipeline).to_list(100)
    
    recommendations = []
    
    for item in emissions_by_category:
        category = item["_id"]
        total = item["total"]
        
        if category == "electricity" and total > 50:
            recommendations.append({
                "category": "Electricity",
                "tip": "Your electricity usage is high. Consider switching to LED bulbs and using 5-star rated appliances.",
                "impact": "High"
            })
        elif category == "transport" and total > 100:
            recommendations.append({
                "category": "Transport",
                "tip": "High transport emissions detected. Try carpooling or using public transport (Metro/Bus) twice a week.",
                "impact": "High"
            })
        elif category == "lpg" and total > 30:
            recommendations.append({
                "category": "LPG",
                "tip": "Ensure your gas stove is serviced regularly to maintain efficiency.",
                "impact": "Medium"
            })
            
    if not recommendations:
        recommendations.append({
            "category": "General",
            "tip": "Great job! Your emissions are within normal limits. Keep it up!",
            "impact": "Low"
        })
        
    return recommendations
