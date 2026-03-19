from fastapi import APIRouter, BackgroundTasks
from app.schemas.common import SchedulePostRequest, ScheduleFacebookPostRequest
from app.services.scheduler_service import schedule_post, schedule_facebook_post, cancel_scheduled

router = APIRouter(prefix="/schedule", tags=["Schedule"])

@router.post("/post")
def schedule_post_api(req: SchedulePostRequest, background_tasks: BackgroundTasks):
    try:
        job_id, task = schedule_post(
            topic=req.topic,
            description=req.description,
            model=req.model,
            count=req.count,
            scheduled_time=req.scheduled_time
        )
    except ValueError as e:
        return {"status": "error", "message": str(e)}

    background_tasks.add_task(task)

    return {
        "status": "ok",
        "id": job_id,
        "scheduled_time": req.scheduled_time,
        "topic": req.topic
    }


@router.post("/fb-post")
def schedule_facebook_api(req: ScheduleFacebookPostRequest, background_tasks: BackgroundTasks):
    try:
        job_id, task = schedule_facebook_post(
            message=req.message,
            image_url=req.image_url,
            scheduled_time=req.scheduled_time
        )
    except ValueError as e:
        return {"status": "error", "message": str(e)}

    background_tasks.add_task(task)

    return {
        "status": "ok",
        "id": job_id,
        "scheduled_time": req.scheduled_time,
        "has_image": bool(req.image_url),
    }


@router.post("/cancel/{job_id}")
def cancel_schedule_api(job_id: str):
    ok = cancel_scheduled(job_id)
    return {
        "status": "ok" if ok else "not_found",
        "id": job_id,
    }