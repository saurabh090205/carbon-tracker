
import asyncio
from database import get_database

async def check_data():
    db = await get_database()
    count = await db.emissions.count_documents({})
    print(f"Total records in 'emissions' collection: {count}")
    
    print("\n--- Recent 5 Records ---")
    cursor = db.emissions.find().sort("_id", -1).limit(5)
    async for doc in cursor:
        print(f"Date: {doc.get('date', 'N/A')} | Category: {doc.get('category')} | Value: {doc.get('value')} | CO2e: {doc.get('co2e')}")

if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(check_data())
