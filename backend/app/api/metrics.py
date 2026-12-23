from fastapi import APIRouter
from app.schemas.scan import BenchmarkMetrics
from app.services.url_ml_model import ML_MODEL_AVAILABLE, MODEL_METRICS

router = APIRouter(prefix="/metrics", tags=["Metrics"])

@router.get("/benchmark", response_model=BenchmarkMetrics)
async def get_benchmark_metrics():
    """
    Measured scores of the loaded URL model. Nothing here is typed in by hand: ml_training/train_url_model.py
    writes the numbers to feature_schema.json when it trains the model.
    """
    return BenchmarkMetrics(available=ML_MODEL_AVAILABLE, **MODEL_METRICS)
