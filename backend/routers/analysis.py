
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any, Optional
import logging

from ml.analysis import AnalysisEngine

router = APIRouter(
    prefix="/analysis",
    tags=["analysis"],
    responses={404: {"description": "Not found"}},
)

logger = logging.getLogger(__name__)
analysis_engine = AnalysisEngine()

@router.get("/global-summary")
async def get_global_summary():
    """Get global emissions summary over time"""
    try:
        return analysis_engine.get_global_summary()
    except Exception as e:
        logger.error(f"Error getting global summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/rankings")
async def get_rankings(year: Optional[int] = None, top_n: int = 10):
    """Get top emitting countries"""
    try:
        return analysis_engine.get_rankings(year, top_n)
    except Exception as e:
        logger.error(f"Error getting rankings: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/drivers")
async def get_drivers():
    """Get analysis of emission drivers"""
    try:
        return analysis_engine.get_drivers_analysis()
    except Exception as e:
        logger.error(f"Error getting drivers: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/explainability")
async def get_explainability(country: Optional[str] = None):
    """Get SHAP explainability values"""
    try:
        return analysis_engine.get_explainability(country)
    except Exception as e:
        logger.error(f"Error getting explainability: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/geo-data")
async def get_geo_data():
    """Get data for map/globe visualization"""
    try:
        return analysis_engine.get_geo_data()
    except Exception as e:
        logger.error(f"Error getting geo data: {e}")
        raise HTTPException(status_code=500, detail=str(e))
