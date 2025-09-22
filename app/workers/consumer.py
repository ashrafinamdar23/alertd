import asyncio
import json
from fastapi import FastAPI
from app.workers.tasks.alert_handler import process_alert_group

async def consume_alert_queue(app: FastAPI):
    logger = app.state.logger
    queue = app.state.alert_queue
    #max_parallel = app.state.config.alert_queue.max_concurrent_tasks
    #timeout_seconds = getattr(app.state.config.alert_queue, "processing_timeout", 5) or 5

    alert_config = getattr(app.state.config, "alert_queue", {})
    max_parallel = getattr(alert_config, "max_concurrent_tasks", 10)
    timeout_seconds = getattr(alert_config, "processing_timeout", 10)

    logger.info("[Consumer] Alert queue consumer started.")

    semaphore = asyncio.Semaphore(max_parallel)

    async def safe_process(item_str):
        try:
            group_data = item_str #json.loads(item_str)
            alerts = group_data.get("alerts", [])
            group_key = group_data.get("group_key")

            async with semaphore:
                await asyncio.wait_for(
                    process_alert_group(group_key, alerts, app),
                    timeout=timeout_seconds
                )
        except asyncio.TimeoutError:
            logger.error(f"[Consumer] Processing timed out for group: {group_data.get('group_key')}")
        except Exception as e:
            logger.exception(f"[Consumer] Error processing queue item: {e}")

    try:
        while True:
            item = await queue.get()
            asyncio.create_task(safe_process(item))
            queue.task_done()
    except asyncio.CancelledError:
        logger.info("[Consumer] Cancel signal received.")
    except Exception as e:
        logger.exception(f"[Consumer] Unexpected error: {e}")
    finally:
        logger.info("[Consumer] Consumer stopped cleanly.")
