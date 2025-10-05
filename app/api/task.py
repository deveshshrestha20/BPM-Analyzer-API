"""
Task Status Routes
Check progress of background tasks
"""
from fastapi import APIRouter, HTTPException
from celery.result import AsyncResult

from app.Schema.responses import TaskStatusResponse

router = APIRouter()


@router.get("/status/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    try:
        task = AsyncResult(task_id)

        if task.state == 'PENDING':
            return {
                'task_id': task_id,
                'state': 'PENDING',
                'status': 'Task queued...'
            }

        elif task.state == 'PROGRESS':
            meta = task.info or {}
            status_message = meta.get('status', 'In progress...')
            title = meta.get('title')
            if title:
                status_message = f"{status_message}: {title}"
            return {
                "task_id": task_id,
            "state": "PROGRESS",
            "progress": meta.get('progress', 0),
            "status": status_message,
            }

        elif task.state == 'SUCCESS':
            return {
                'task_id': task_id,
                'state': 'SUCCESS',
                "status": "Analysis complete!",
                "result": task.result
            }

        elif task.state == 'FAILURE':
            return {
                "task_id": task_id,
                "state": "FAILURE",
                "status": "Task failed.",
                "error": str(task.info)
            }

        return {"task_id": task_id, "state": task.state, "status": str(task.info)}

    except Exception as e:
        raise HTTPException(500, f"Failed to get status: {str(e)}")