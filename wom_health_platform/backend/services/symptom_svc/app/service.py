from sqlalchemy.orm import Session
from backend.lib.shared_core.audit import get_logger
from . import models, schemas

logger = get_logger("symptom_svc")

def create_log(db: Session, log: schemas.LogCreate, user_id: str):
    db_log = models.SymptomLog(
        user_id=user_id,
        timestamp=log.timestamp,
        category=log.category,
        key=log.key,
        value=log.value,
        notes=log.notes
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    
    logger.info("Symptom Logged", extra={"payload": {"category": log.category, "user_id": user_id}})
    return db_log

def get_logs(db: Session, user_id: str, skip: int = 0, limit: int = 100):
    # Returns logs ordered by most recent first
    return db.query(models.SymptomLog)\
             .filter(models.SymptomLog.user_id == user_id)\
             .order_by(models.SymptomLog.timestamp.desc())\
             .offset(skip)\
             .limit(limit)\
             .all()