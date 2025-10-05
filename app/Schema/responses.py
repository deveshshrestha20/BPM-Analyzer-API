from typing import List, Optional

from pydantic import BaseModel, Field

class AlgorithmResult(BaseModel):
    bpm: float = Field(..., description="BPM detected by this specific algorithm")
    confidence: float = Field(..., ge=0, le=1, description="Confidence score from this algorithm")

class ComponentResults(BaseModel):
    madmom: AlgorithmResult
    onset: AlgorithmResult
    tempogram: AlgorithmResult


class TaskSubmittedResponse(BaseModel):
    success: bool
    task_id: str
    message: str
    status_url: str

class FinalCalculatedResponse(BaseModel):
    success: bool
    file_id: str
    title: str
    duration: float
    file_size_mb: float
    download_url: Optional[str] = None
    bpm: float = Field(..., description="Detected BPM")
    bpm_rounded: int = Field(...,description="BPM rounded to the nearest integer")
    confidence: float = Field(..., ge=0, le=1, description="Confidence score 0-1")
    beat_times: List[float] = Field(..., description="Beat positions in seconds")
    beat_count: int = Field(..., description="Total number of beats detected")
    analysis_time: float = Field(..., description="Analysis time in seconds")
    method: str = Field(..., description="Analysis method used")
    component_results: ComponentResults = Field(..., description="Individual results from each analysis method")


class TaskStatusResponse(BaseModel):
    task_id: str
    state: str
    progress: Optional[int] = None
    status: Optional[str] = None
    error: Optional[str] = None
    result: Optional[FinalCalculatedResponse] = None

# class AnalysisResult(BaseModel):
#     title: str
#     bpm: float
#     confidence: float
#     beat_times: List[float]
#     bpm_rounded: int
#     method: str
#
# class TaskStatusResponse(BaseModel):
#     task_id: str
#     state: str
#     status: str
#     result: Optional[AnalysisResult] = None
#     error: Optional[str] = None

