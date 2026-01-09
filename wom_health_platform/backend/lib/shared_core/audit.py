import logging
import json
import uuid
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Any, Dict

# Context Variables for Request Tracing
request_id_ctx = ContextVar("request_id", default="system")
user_id_ctx = ContextVar("user_id", default="anonymous")

# PII Fields to automatically redact
SENSITIVE_FIELDS = {"password", "token", "ssn", "email", "address"}

class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "request_id": request_id_ctx.get(),
            "user_id": user_id_ctx.get(),
            "module": record.module,
        }
        
        # Merge extra fields if passed
        if hasattr(record, "payload"):
            log_record["payload"] = self._mask_pii(record.payload)
            
        return json.dumps(log_record)

    def _mask_pii(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Recursive PII masking."""
        clean_data = {}
        for k, v in data.items():
            if k.lower() in SENSITIVE_FIELDS:
                clean_data[k] = "***REDACTED***"
            elif isinstance(v, dict):
                clean_data[k] = self._mask_pii(v)
            else:
                clean_data[k] = v
        return clean_data

def get_logger(name: str):
    logger = logging.getLogger(name)
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger