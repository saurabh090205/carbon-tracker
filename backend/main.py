
from fastapi import FastAPI
from routers import auth, emissions, ocr, recommendations, calculator, forecasting, analysis
from fastapi.middleware.cors import CORSMiddleware
from database import client

app = FastAPI(title="Carbon Footprint Platform API")

@app.on_event("startup")
async def startup_db_client():
    try:
        await client.admin.command('ping')
        print("✅ Successfully connected to MongoDB!")
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB: {e}")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(emissions.router, prefix="/emissions", tags=["Emissions"])
app.include_router(ocr.router, prefix="/ocr", tags=["OCR"])
app.include_router(recommendations.router, prefix="/recommendations", tags=["Recommendations"])
app.include_router(calculator.router, prefix="/calculator", tags=["Calculator"])
app.include_router(forecasting.router)
app.include_router(analysis.router)

@app.get("/")
async def root():
    return {"message": "Welcome to the Carbon Footprint Platform API"}
