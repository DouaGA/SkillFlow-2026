import logging
import json
from datetime import datetime
from pathlib import Path

# Configuration de l'audit logger
AUDIT_LOG_FILE = Path(__file__).parent.parent.parent / "logs" / "audit_sentinel.log"
AUDIT_LOG_FILE.parent.mkdir(exist_ok=True)

audit_logger = logging.getLogger("sentinel_audit")
audit_logger.setLevel(logging.INFO)

# Handler pour fichier
fh = logging.FileHandler(AUDIT_LOG_FILE)
fh.setFormatter(logging.Formatter('%(message)s'))
audit_logger.addHandler(fh)

async def log_action(user_id: str, action: str, resource: str, status: str, details: dict = None):
    """Enregistre une action dans le log d'audit Sentinel"""
    entry = {
        "timestamp": datetime.now().isoformat(),
        "user_id": user_id,
        "action": action,
        "resource": resource,
        "status": status,
        "details": details or {}
    }
    audit_logger.info(json.dumps(entry))
