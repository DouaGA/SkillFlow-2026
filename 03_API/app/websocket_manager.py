"""
WebSocket Handler pour synchronisation en temps réel
Frontend ↔ Backend
"""

import logging
from fastapi import WebSocket
from typing import Set, Dict, List
import json
from datetime import datetime

logger = logging.getLogger(__name__)

class ConnectionManager:
    """Gestionnaire des connexions WebSocket"""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self.user_connections: Dict[str, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str = None):
        """Accepter une connexion WebSocket"""
        await websocket.accept()
        self.active_connections.add(websocket)
        
        if user_id:
            if user_id not in self.user_connections:
                self.user_connections[user_id] = []
            self.user_connections[user_id].append(websocket)
        
        logger.info(f"✓ WebSocket connected: {user_id or 'anonymous'} - Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket, user_id: str = None):
        """Déconnecter un WebSocket"""
        if websocket in self.active_connections:
            self.active_connections.discard(websocket)
        
        if user_id and user_id in self.user_connections:
            self.user_connections[user_id].remove(websocket)
        
        logger.info(f"✓ WebSocket disconnected - Remaining: {len(self.active_connections)}")
    
    async def broadcast(self, message: Dict):
        """Envoyer un message à tous les clients connectés"""
        if not self.active_connections:
            return
        
        payload = json.dumps({
            "timestamp": datetime.utcnow().isoformat(),
            **message
        })
        
        for connection in list(self.active_connections):
            try:
                await connection.send_text(payload)
            except Exception as e:
                logger.error(f"Error broadcasting: {e}")
                self.active_connections.discard(connection)
    
    async def send_to_user(self, user_id: str, message: Dict):
        """Envoyer un message à un utilisateur spécifique"""
        if user_id not in self.user_connections:
            return
        
        payload = json.dumps({
            "timestamp": datetime.utcnow().isoformat(),
            **message
        })
        
        for connection in self.user_connections[user_id]:
            try:
                await connection.send_text(payload)
            except Exception as e:
                logger.error(f"Error sending to user: {e}")
    
    async def notify_demande_created(self, demande: Dict):
        """Notifier que une demande a été créée"""
        await self.broadcast({
            "event": "demande_created",
            "data": demande
        })
    
    async def notify_demande_updated(self, demande_id: str, demande: Dict):
        """Notifier que une demande a été modifiée"""
        await self.broadcast({
            "event": "demande_updated",
            "data": {
                "_id": demande_id,
                **demande
            }
        })
    
    async def notify_formation_created(self, formation: Dict):
        """Notifier que une formation a été créée"""
        await self.broadcast({
            "event": "formation_created",
            "data": formation
        })
    
    async def notify_sync_status(self, status: str, message: str, details: Dict = None):
        """Notifier le statut de synchronisation"""
        await self.broadcast({
            "event": "sync_status",
            "status": status,
            "message": message,
            "details": details or {}
        })


# Instance globale
manager = ConnectionManager()
