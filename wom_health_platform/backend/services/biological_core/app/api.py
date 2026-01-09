
from fastapi.responses import JSONResponse
from datetime import date
from typing import Optional
import logging
from .schemas import BatchCalculationRequest, BatchCalculationResponse
from .schemas import CalculationRequest, CyclePrediction
from .engine import cycle, alerts

import hashlib
from fastapi import APIRouter, HTTPException, Response, Header


# Configure Local Logger
logger = logging.getLogger("bio_core")
handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter('{"timestamp": "%(asctime)s", "level": "%(levelname)s", "module": "bio_core", "message": "%(message)s"}'))
logger.addHandler(handler)
logger.setLevel(logging.INFO)

router = APIRouter()

def generate_etag(request: CalculationRequest) -> str:
    # Create a unique hash of the immutable input
    # Since model is frozen, hash() works, but we want a stable string hash
    payload_str = f"{request.last_period_start}{request.avg_cycle_length}{request.known_luteal_phase}"
    return hashlib.md5(payload_str.encode()).hexdigest()

@router.post("/calculate", response_model=CyclePrediction)
def calculate_cycle_endpoint(
    request: CalculationRequest,
    response: Response,
    if_none_match: str | None = Header(default=None) # Capture client's ETag
):
    # 1. Generate ETag for this input
    current_etag = generate_etag(request)
    
    # 2. Check if client already has this version
    if if_none_match == current_etag:
        # Optimization: Return 304 immediately. No calc. No serialization.
        return Response(status_code=304)
    
    # 3. Process
    try:
        prediction = cycle.calculate_cycle(request)
        
        # 4. Set Header for next time
        response.headers["ETag"] = current_etag
        # Optional: Cache-Control to tell browser to cache for 1 hour
        response.headers["Cache-Control"] = "private, max-age=3600"
        
        return prediction
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/alerts")
def get_alerts_endpoint(
    request: CalculationRequest, 
    target_date: Optional[date] = None
):
    if not target_date:
        target_date = date.today()
        
    try:
        prediction = cycle.calculate_cycle(request)
        active_alerts = alerts.generate_daily_alerts(prediction, target_date)
        return {"date": target_date, "alerts": active_alerts}
    except ValueError as ve:
        return JSONResponse(status_code=422, content={"detail": str(ve)})
    except Exception as e:
        logger.error(f"Alert Failure: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal Alert Logic Error")
    
@router.post("/calculate/batch", response_model=BatchCalculationResponse)
def calculate_batch_endpoint(batch_req: BatchCalculationRequest):
    """
    Optimized endpoint for Nightly Jobs.
    Processes multiple user contexts in a single HTTP Round Trip.
    """
    results = {}
    failures = {}
    
    # In a CPU-bound scenario with massive batches, 
    # we could use ProcessPoolExecutor here. 
    # For date math, simple loop is usually faster than multiprocessing overhead 
    # unless batch size > 10,000.
    
    for req_id, calc_req in batch_req.requests.items():
        try:
            # Leverages the LRU Cache automatically
            results[req_id] = cycle.calculate_cycle(calc_req)
        except Exception as e:
            failures[req_id] = str(e)
            
    return BatchCalculationResponse(results=results, failed_ids=failures)
