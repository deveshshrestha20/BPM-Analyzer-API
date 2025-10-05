"""
YouTube API Routes - Clean and Simple
Single endpoint for YouTube BPM analysis
"""
from fastapi import APIRouter, HTTPException
from app.Schema.requests import YouTubeRequest
from app.Schema.responses import TaskSubmittedResponse
from app.tasks.youtube_tasks import analyze_from_url

router = APIRouter()


@router.post("/analyze", response_model=TaskSubmittedResponse)
async def analyze_video(request: YouTubeRequest):
    """
    Analyze BPM from YouTube URL

    This endpoint does everything:
    1. Downloads the YouTube video
    2. Converts to WAV format
    3. Preprocesses with HPSS
    4. Analyzes BPM with madmom

    Everything happens in the background via Celery.
    You get a task_id immediately and can check progress.

   """
    try:
        # Submit task to Celery - returns immediately
        task = analyze_from_url.apply_async(
            args=[str(request.url)]
        )

        return TaskSubmittedResponse(
            success=True,
            task_id=task.id,
            message="BPM analysis started",
            status_url=f"/status/{task.id}"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to start analysis: {str(e)}"
        )