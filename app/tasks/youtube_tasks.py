"""
Celery Tasks for YouTube BPM Analysis
Single task that handles the complete workflow
"""
import uuid
from pathlib import Path

from celery import Task
from app.celery.celery_app import celery_app
from app.core.youtube_converter import YoutubeToWAV
from app.core.bpm_calculator import BPMCalculator
from datetime import datetime, timedelta, timezone


class CallbackTask(Task):
    """Custom task class with callbacks for logging"""

    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Called when task fails"""
        print(f"Task {task_id} failed: {exc}")

    def on_success(self, retval, task_id, args, kwargs):
        """Called when task succeeds"""
        print(f" Task {task_id} completed successfully")


@celery_app.task(
    bind=True,
    base=CallbackTask,
    name='app.tasks.youtube_tasks.analyze_from_url',
    max_retries=3,
    default_retry_delay=60,
    time_limit=900,  # 15 minute hard limit
    soft_time_limit=840,  # 14 minute soft limit (warning)
)
def analyze_from_url(self, url: str, min_bpm: int = 60, max_bpm: int = 200):
    """Complete YouTube to BPM Analysis Pipeline for local execution."""
    file_id = str(uuid.uuid4())
    local_wav_path: Path = None  # CHANGED: We now track the local path.

    try:
        # Fetch Video Information
        self.update_state(state='PROGRESS', meta={'status': 'Fetching video information...','progress': 10})
        converter = YoutubeToWAV()
        video_info = converter.get_video_info_sync(url)
        title = video_info.get('title', 'Unknown')
        duration = video_info.get('duration', 0)
        print(f"Video: {title} ({duration}s)")

        # --- Download and Convert to WAV ---
        self.update_state(state='PROGRESS', meta={
                'status': f'Downloading: {title}',
                'progress': 30, # <-- ADDED
                'title': title,
                'duration': duration,
            }
        )
        local_wav_path, file_size = converter.convert_to_wav_sync(url, file_id)
        print(f"Downloaded and converted to {local_wav_path} ({file_size:.2f}MB)")

        # --- Preprocess and Analyze BPM ---
        self.update_state(state='PROGRESS', meta={
                'status': 'Analyzing BPM (this can take a few minutes)...',
                'progress': 60,
                'title': title,
                'duration': duration,
                'file_size_mb': round(file_size, 2),
            }
        )
        calculator = BPMCalculator()
        # CHANGED: Pass the local_wav_path directly to the calculator.
        analysis = calculator.analyze_bpm_sync(local_wav_path, min_bpm, max_bpm)
        print(f"BPM: {analysis['bpm']:.2f} (confidence: {analysis['confidence']:.2f})")

        final_result = {
            'success': True,  # <-- ADDED
            'file_id': file_id, # <-- ADDED
            'title': title,
            'duration': duration,
            'file_size_mb': round(file_size, 2),
            'download_url': None,
            **analysis,
        }
        return final_result

    except Exception as e:
        error_msg = str(e)
        print(f"Error in analyze_from_url: {error_msg}")
        raise

    finally:
        if local_wav_path and local_wav_path.exists():
            print(f"Cleaning up main temporary file: {local_wav_path}")
            try:
                local_wav_path.unlink()
            except Exception as cleanup_error:
                print(f"Error during local file cleanup: {cleanup_error}")



