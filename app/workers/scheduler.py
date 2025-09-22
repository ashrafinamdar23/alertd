from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI
import time
import asyncio
from functools import wraps

from app.utils.serializer import serialize_alert

scheduler = AsyncIOScheduler()
app_logger = None
app_state = None
running_tasks: list[asyncio.Task] = []  # Track consumer/background tasks

# Timed job wrapper
def timed_job(name: str = "job"):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start = time.perf_counter()
            try:
                app_logger.info(f"[Scheduler] Running {name}...")
                return func(*args, **kwargs)
            except Exception:
                app_logger.exception(f"[Scheduler] Error in {name}")
            finally:
                elapsed = (time.perf_counter() - start) * 1000
                app_logger.info(f"[Scheduler] {name} completed in {elapsed:.2f} ms")
        return wrapper
    return decorator

# Register background tasks for later shutdown
def register_task(task: asyncio.Task):
    running_tasks.append(task)

# Cancel all running tasks on shutdown
async def cancel_all_tasks():
    if not running_tasks:
        app_logger.info("No background tasks to cancel.")
        return

    app_logger.info(f"Cancelling {len(running_tasks)} background task(s)...")

    for i, task in enumerate(running_tasks, 1):
        if task.done():
            app_logger.info(f"Task-{i} already completed.")
            continue

        task.cancel()
        try:
            await task
            app_logger.info(f"Task-{i} cancelled gracefully.")
        except asyncio.CancelledError:
            app_logger.info(f"Task-{i} cancellation acknowledged.")
        except Exception as e:
            app_logger.exception(f"Task-{i} raised unexpected error during cancellation: {e}")

# Start scheduler and heartbeat job
def start_scheduler(app: FastAPI):
    global app_logger, app_state
    app_logger = app.state.logger
    app_state = app.state

    interval = getattr(app.state.config.scheduler, "alert_processing_interval", 60)

    scheduler.add_job(
        log_heartbeat,
        trigger="interval",
        seconds=interval,
        coalesce=True,
        max_instances=1
    )

    scheduler.add_job(
        alert_processor_job,
        trigger="interval",
        seconds=interval,
        coalesce=True,
        max_instances=1
    )
    scheduler.start()
    app_logger.info(f"APScheduler started with interval: {interval} seconds")




@timed_job("alert_processor")
def alert_processor_job():
    try:
        session_factory = app_state.db_sessionmaker
        queue = app_state.alert_queue
        logger = app_logger

        with session_factory() as db:
            from app.models.catchtower.alert import Alert
            from datetime import datetime, timedelta

            now = datetime.utcnow()
            two_minutes_ago = now - timedelta(minutes=2)

            alerts = db.query(Alert).filter(
                Alert.status.in_(["init", "PENDING"]),
                Alert.timestamp >= two_minutes_ago
            ).all()

            if not alerts:
                logger.info("[Scheduler] No alerts to process.")
                return

            # Step 1: Group alerts
            grouped = {}
            for alert in alerts:
                key = (alert.cluster, alert.network_element)
                grouped.setdefault(key, []).append(alert)

            # Step 2: Update status to PROCESSING
            for alert in alerts:
                alert.status = "PROCESSING"
            db.commit()
            logger.info(f"[Scheduler] Marked {len(alerts)} alerts as PROCESSING.")

            # Step 3: Enqueue each group
            for (cluster, ne), group in grouped.items():
                queue.put_nowait({
                    "cluster": cluster,
                    "network_element": ne,
                    "alerts": [serialize_alert(a) for a in group]  # You can also pass full objects if needed
                })
                logger.info(f"[Scheduler] Enqueued group: {cluster}/{ne} ({len(group)} alerts)")

    except Exception:
        app_logger.exception("[Scheduler] Error in alert_processor_job")

# Stop scheduler
def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        if app_logger:
            app_logger.info("APScheduler stopped.")

# Example job
@timed_job("heartbeat")
def log_heartbeat():
    try:
        app_logger.info("[Scheduler] Running heartbeat check...")
        #app_state.alert_queue.put_nowait("heartbeat")
    except Exception:
        app_logger.exception("[Scheduler] Error during heartbeat")
