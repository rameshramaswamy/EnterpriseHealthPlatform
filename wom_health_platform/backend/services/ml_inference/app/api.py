import asyncio
from fastapi import APIRouter, HTTPException
from .schemas import InferenceRequest, InferenceResponse
from .service import run_inference
from fastapi import APIRouter, HTTPException, BackgroundTasks
from backend.services.ml_inference.models.registry import model_registry

from typing import List
from .schemas import InferenceRequest, InferenceResponse
from .service import run_inference

class BatchInferenceRequest(BaseModel):
    requests: List[InferenceRequest]
    
router = APIRouter()

@router.post("/predict", response_model=InferenceResponse)
def predict_state(request: InferenceRequest):
    """
    Returns the probabilistic cycle state based on physiological readings.
    """
    try:
        if not request.readings:
            raise ValueError("No readings provided")
            
        result = run_inference(request)
        return result
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model Inference Failed: {str(e)}")
    
@router.post("/admin/reload-model")
def trigger_reload(background_tasks: BackgroundTasks):
    """
    Admin endpoint to refresh the model from disk/S3.
    """
    # Use BackgroundTasks so we return "Accepted" immediately
    background_tasks.add_task(model_registry.reload_model)
    return {"status": "reload_initiated", "current_version": model_registry.version}



@router.post("/predict/batch")
async def predict_batch(batch: BatchInferenceRequest):
    """
    Process multiple inference requests concurrently.
    """
    results = []
    # Use asyncio.gather to run them in parallel on the ThreadPool
    tasks = [run_inference(req) for req in batch.requests]
    
    # Return all results (or errors)
    # return_exceptions=True prevents one failure from stopping the batch
    responses = await asyncio.gather(*tasks, return_exceptions=True)
    
    for res in responses:
        if isinstance(res, Exception):
            results.append({"error": str(res)})
        else:
            results.append(res)
            
    return results