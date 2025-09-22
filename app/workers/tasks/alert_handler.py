# app/tasks/alert_handler.py

from typing import List
from fastapi import FastAPI
from sqlalchemy.orm import Session
from app.models.catchtower.alert import Alert  # adjust import path if needed

async def process_alert_group(group_key: str, alerts: List[dict], app: FastAPI):
    logger = app.state.logger
    db: Session = app.state.db_sessionmaker()

    logger.info(f"[Processor] Handling group: {group_key} with {len(alerts)} alerts")

    try:
        # STEP 1: Fetch existing incident (if any)
        customer = alerts[0]["customer"]
        cluster = alerts[0]["cluster"]
        network_element = alerts[0]["network_element"]

        # Sample lookup logic (you'll adapt this based on how incidents are stored)
        incident_id = None  # Placeholder for lookup
        # incident = db.query(Incident).filter(...).first()

        if not incident_id:
            # STEP 2: Create new incident
            logger.info(f"[Processor] No open incident found. Creating new.")
            # incident_id = create_jira_incident(...) or internal_incident_id
            incident_id = "INC123456"  # mock

        else:
            # STEP 3: Update existing incident
            logger.info(f"[Processor] Existing incident found: {incident_id}. Updating.")

        # STEP 4: Update alerts
        alert_ids = [a["id"] for a in alerts]
        db.query(Alert).filter(Alert.id.in_(alert_ids)).update(
            {"status": "PROCESSED","reason": "incident_processed", "incident_id": incident_id},
            synchronize_session=False
        )
        db.commit()

        logger.info(f"[Processor] Updated {len(alert_ids)} alerts with incident: {incident_id}")

    except Exception as e:
        logger.exception(f"[Processor] Error in processing group {group_key}")
    finally:
        db.close()
