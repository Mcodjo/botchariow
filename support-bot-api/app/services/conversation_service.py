"""
Service de gestion de l'historique des conversations
Permet au bot de maintenir le contexte entre les messages
"""

from typing import Dict, List, Any
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class ConversationService:
    """Service pour gérer l'historique des conversations"""
    
    def __init__(self, max_history_per_conversation: int = 20, history_expiry_minutes: int = 120):
        """
        Args:
            max_history_per_conversation: Nombre max de messages par conversation
            history_expiry_minutes: Durée de vie d'une conversation en minutes
        """
        self.conversations: Dict[str, Dict[str, Any]] = {}  # {conversation_id: {messages: [], last_updated: datetime}}
        self.max_history = max_history_per_conversation
        self.expiry_minutes = history_expiry_minutes
    
    def add_message(self, conversation_id: str, role: str, content: str):
        """
        Ajouter un message à l'historique
        
        Args:
            conversation_id: ID de la conversation
            role: 'user' ou 'assistant'
            content: Contenu du message
        """
        # Nettoyer les conversations expirées
        self._cleanup_expired_conversations()
        
        # Créer la conversation si elle n'existe pas
        if conversation_id not in self.conversations:
            self.conversations[conversation_id] = {
                "messages": [],
                "last_updated": datetime.now(),
                "created_at": datetime.now()
            }
        
        # Ajouter le message
        self.conversations[conversation_id]["messages"].append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        
        # Limiter la taille de l'historique
        messages = self.conversations[conversation_id]["messages"]
        if len(messages) > self.max_history:
            # Garder toujours le premier message (contexte) et les N derniers
            self.conversations[conversation_id]["messages"] = [messages[0]] + messages[-(self.max_history-1):]
        
        # Mettre à jour le timestamp
        self.conversations[conversation_id]["last_updated"] = datetime.now()
        
        logger.info(f"Message ajouté à la conversation {conversation_id}: {role} ({len(content)} caractères)")
    
    def get_history(self, conversation_id: str) -> List[Dict[str, str]]:
        """
        Récupérer l'historique d'une conversation
        
        Returns:
            Liste de messages au format [{"role": "user", "content": "..."}, ...]
        """
        if conversation_id not in self.conversations:
            return []
        
        messages = self.conversations[conversation_id]["messages"]
        
        # Retourner uniquement role et content (format pour l'API Groq)
        return [{"role": msg["role"], "content": msg["content"]} for msg in messages]
    
    def get_conversation_summary(self, conversation_id: str) -> Dict[str, Any]:
        """Obtenir un résumé de la conversation"""
        if conversation_id not in self.conversations:
            return {
                "exists": False,
                "message_count": 0
            }
        
        conv = self.conversations[conversation_id]
        messages = conv["messages"]
        
        return {
            "exists": True,
            "message_count": len(messages),
            "created_at": conv["created_at"].isoformat(),
            "last_updated": conv["last_updated"].isoformat(),
            "duration_minutes": (datetime.now() - conv["created_at"]).total_seconds() / 60
        }
    
    def clear_conversation(self, conversation_id: str):
        """Effacer une conversation"""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
            logger.info(f"Conversation {conversation_id} effacée")
    
    def _cleanup_expired_conversations(self):
        """Nettoyer les conversations expirées"""
        now = datetime.now()
        expired_ids = []
        
        for conv_id, conv_data in self.conversations.items():
            last_updated = conv_data["last_updated"]
            age_minutes = (now - last_updated).total_seconds() / 60
            
            if age_minutes > self.expiry_minutes:
                expired_ids.append(conv_id)
        
        for conv_id in expired_ids:
            del self.conversations[conv_id]
            logger.info(f"Conversation {conv_id} expirée et nettoyée (inactivité: {age_minutes:.1f} min)")
    
    def get_stats(self) -> Dict[str, Any]:
        """Obtenir les statistiques globales"""
        total_messages = sum(len(conv["messages"]) for conv in self.conversations.values())
        
        return {
            "active_conversations": len(self.conversations),
            "total_messages": total_messages,
            "avg_messages_per_conversation": total_messages / len(self.conversations) if self.conversations else 0
        }


# Instance singleton
conversation_service = ConversationService()
