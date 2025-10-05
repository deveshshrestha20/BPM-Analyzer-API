from typing import Optional

from pydantic import BaseModel, HttpUrl, Field


class YouTubeRequest(BaseModel):
    url: HttpUrl
    quality: Optional[str] = "192"  # Audio quality in kbps

class BPMCalculateRequest(BaseModel):
    file_id: str = Field(..., description="File ID from conversion")
    min_bpm: Optional[int] = Field(60, ge=30, le=300, description="Minimum BPM")
    max_bpm: Optional[int] = Field(200, ge=60, le=400, description="Maximum BPM")
    guitar_optimized: Optional[bool] = Field(False, description="Use guitar-specific analysis")

