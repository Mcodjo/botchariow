"""
Service de notification pour les transferts vers conseillers
Envoie des alertes par email et/ou webhook
"""

import os
import smtplib
import httpx
import logging
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Charger le fichier .env
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)

logger = logging.getLogger("uvicorn.error")


class NotificationService:
    """Service pour notifier les conseillers des transferts"""
    
    def __init__(self):
        # Config Email
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.support_email = os.getenv("SUPPORT_EMAIL", "")
        
        # Config Webhook
        self.webhook_url = os.getenv("SUPPORT_WEBHOOK_URL", "")
        
        # Config Boutique
        self.shop_name = os.getenv("SHOP_NAME", "Chariow")
    
    async def notify_transfer(
        self,
        customer_email: str,
        customer_name: str,
        reason: str,
        message: str,
        conversation_id: str,
        metadata: Dict[str, Any] = None,
        conversation_history: list = None,
        context_details: Dict[str, Any] = None
    ) -> bool:
        """
        Notifier l'équipe support d'un transfert avec détails complets
        
        Args:
            customer_email: Email du client
            customer_name: Nom du client
            reason: Raison du transfert
            message: Message du client (dernier message)
            conversation_id: ID de la conversation
            metadata: Métadonnées supplémentaires (commandes, etc.)
            conversation_history: Historique complet de la conversation
            context_details: Détails contextuels (produits concernés, commandes, résumé)
        """
        success = True
        
        # Envoyer email si configuré
        if self.support_email and self.smtp_user:
            email_sent = await self._send_email_notification(
                customer_email, customer_name, reason, message, 
                conversation_id, metadata, conversation_history, context_details
            )
            success = success and email_sent
        
        # Envoyer webhook si configuré
        if self.webhook_url:
            webhook_sent = await self._send_webhook_notification(
                customer_email, customer_name, reason, message,
                conversation_id, metadata, conversation_history, context_details
            )
            success = success and webhook_sent
        
        if not self.support_email and not self.webhook_url:
            logger.warning(f"⚠️ Aucun canal de notification configuré pour le transfert - Conversation: {conversation_id}")
        
        return success
    
    async def _send_email_notification(
        self,
        customer_email: str,
        customer_name: str,
        reason: str,
        message: str,
        conversation_id: str,
        metadata: Optional[Dict[str, Any]],
        conversation_history: list = None,
        context_details: Dict[str, Any] = None
    ) -> bool:
        """Envoyer une notification par email avec détails complets"""
        try:
            msg = MIMEMultipart("alternative")
            msg["From"] = self.smtp_user
            msg["To"] = self.support_email
            msg["Subject"] = f"🚨 Transfert Support - {customer_name} ({reason})"
            
            # Extraire les métadonnées
            orders_count = metadata.get("orders_count", 0) if metadata else 0
            total_spent = metadata.get("total_spent", 0) if metadata else 0
            
            # Préparer l'historique de conversation HTML
            conversation_html = ""
            if conversation_history:
                conversation_html = '<div class="section"><div class="section-title">📜 Historique de la Conversation</div><div class="conversation-box">'
                for msg_item in conversation_history[-10:]:  # Derniers 10 messages max
                    role = msg_item.get("role", "user")
                    content = msg_item.get("content", "")
                    if role == "user":
                        conversation_html += f'<div class="msg-user"><strong>👤 Client:</strong> {content}</div>'
                    else:
                        conversation_html += f'<div class="msg-bot"><strong>🤖 Bot:</strong> {content}</div>'
                conversation_html += '</div></div>'
            
            # Préparer le contexte détaillé HTML
            context_html = ""
            if context_details:
                context_html = '<div class="section"><div class="section-title">📋 Contexte Détaillé de la Demande</div>'
                
                # Résumé de la demande
                if context_details.get("summary"):
                    context_html += f'<div class="context-box summary"><strong>📝 Résumé:</strong><p>{context_details["summary"]}</p></div>'
                
                # Produit concerné
                if context_details.get("product"):
                    product = context_details["product"]
                    context_html += f'<div class="context-box product"><strong>📦 Produit concerné:</strong><p>{product.get("name", "N/A")} - {product.get("price", "N/A")} XOF</p></div>'
                
                # Commande concernée
                if context_details.get("order"):
                    order = context_details["order"]
                    context_html += f'<div class="context-box order"><strong>🛒 Commande concernée:</strong><p>#{order.get("id", "N/A")} - {order.get("date", "N/A")} - {order.get("total", "N/A")} XOF - Statut: {order.get("status", "N/A")}</p></div>'
                
                # Licence concernée
                if context_details.get("license"):
                    license_info = context_details["license"]
                    context_html += f'<div class="context-box license"><strong>🔑 Licence concernée:</strong><p>{license_info.get("product", "N/A")} - Expire: {license_info.get("expiry", "N/A")}</p></div>'
                
                # Actions déjà tentées
                if context_details.get("actions_tried"):
                    context_html += '<div class="context-box actions"><strong>✅ Actions déjà tentées par le bot:</strong><ul>'
                    for action in context_details["actions_tried"]:
                        context_html += f'<li>{action}</li>'
                    context_html += '</ul></div>'
                
                context_html += '</div>'
            
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <style>
                    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }}
                    .container {{ max-width: 700px; margin: 0 auto; background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }}
                    .header {{ background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%); color: white; padding: 30px; text-align: center; }}
                    .header h1 {{ margin: 0; font-size: 24px; }}
                    .alert-icon {{ font-size: 48px; margin-bottom: 10px; }}
                    .content {{ padding: 30px; }}
                    .section {{ margin: 25px 0; }}
                    .section-title {{ font-size: 14px; font-weight: 600; color: #666; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 12px; border-bottom: 2px solid #e5e7eb; padding-bottom: 8px; }}
                    .info-box {{ background: #f9fafb; border-left: 4px solid #3b82f6; padding: 15px; border-radius: 4px; margin: 10px 0; }}
                    .info-label {{ font-weight: 600; color: #374151; }}
                    .info-value {{ color: #6b7280; margin-top: 5px; }}
                    .reason-box {{ background: #fef3c7; border-left: 4px solid #f59e0b; padding: 15px; border-radius: 4px; margin: 15px 0; }}
                    .reason-box strong {{ color: #92400e; }}
                    .message-box {{ background: #f3f4f6; padding: 20px; border-radius: 8px; margin: 15px 0; border: 1px solid #e5e7eb; }}
                    .message-text {{ color: #374151; line-height: 1.6; font-style: italic; }}
                    .stats {{ display: flex; gap: 15px; margin: 20px 0; }}
                    .stat {{ flex: 1; background: #f9fafb; padding: 15px; border-radius: 8px; text-align: center; }}
                    .stat-value {{ font-size: 24px; font-weight: bold; color: #3b82f6; }}
                    .stat-label {{ font-size: 12px; color: #6b7280; margin-top: 5px; }}
                    .action-button {{ display: inline-block; background: #3b82f6; color: white; padding: 12px 30px; border-radius: 6px; text-decoration: none; font-weight: 600; margin: 20px 0; }}
                    .footer {{ background: #f9fafb; padding: 20px; text-align: center; border-top: 1px solid #e5e7eb; }}
                    .footer-text {{ color: #6b7280; font-size: 13px; }}
                    .timestamp {{ color: #9ca3af; font-size: 12px; text-align: right; margin-top: 20px; }}
                    .conversation-box {{ background: #f9fafb; border-radius: 8px; padding: 15px; max-height: 400px; overflow-y: auto; }}
                    .msg-user {{ background: #dbeafe; padding: 10px 15px; border-radius: 8px; margin: 8px 0; border-left: 3px solid #3b82f6; }}
                    .msg-bot {{ background: #f3f4f6; padding: 10px 15px; border-radius: 8px; margin: 8px 0; border-left: 3px solid #6b7280; }}
                    .context-box {{ background: #f0fdf4; border-left: 4px solid #22c55e; padding: 12px 15px; border-radius: 4px; margin: 10px 0; }}
                    .context-box.summary {{ background: #eff6ff; border-left-color: #3b82f6; }}
                    .context-box.product {{ background: #fef3c7; border-left-color: #f59e0b; }}
                    .context-box.order {{ background: #fce7f3; border-left-color: #ec4899; }}
                    .context-box.license {{ background: #e0e7ff; border-left-color: #6366f1; }}
                    .context-box.actions {{ background: #f0fdf4; border-left-color: #22c55e; }}
                    .context-box p {{ margin: 5px 0 0 0; color: #374151; }}
                    .context-box ul {{ margin: 5px 0 0 0; padding-left: 20px; color: #374151; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <div class="alert-icon">🚨</div>
                        <h1>Transfert vers Support Humain</h1>
                    </div>
                    <div class="content">
                        <div class="section">
                            <div class="section-title">👤 Informations Client</div>
                            <div class="info-box">
                                <div class="info-label">Nom</div>
                                <div class="info-value">{customer_name}</div>
                            </div>
                            <div class="info-box">
                                <div class="info-label">Email</div>
                                <div class="info-value">{customer_email}</div>
                            </div>
                            <div class="info-box">
                                <div class="info-label">ID Conversation</div>
                                <div class="info-value">{conversation_id}</div>
                            </div>
                        </div>
                        
                        <div class="stats">
                            <div class="stat">
                                <div class="stat-value">{orders_count}</div>
                                <div class="stat-label">Commandes</div>
                            </div>
                            <div class="stat">
                                <div class="stat-value">{total_spent:,}</div>
                                <div class="stat-label">XOF dépensés</div>
                            </div>
                        </div>
                        
                        <div class="reason-box">
                            <strong>🎯 Raison du transfert :</strong> {reason}
                        </div>
                        
                        {context_html}
                        
                        {conversation_html}
                        
                        <div class="section">
                            <div class="section-title">💬 Dernier Message du Client</div>
                            <div class="message-box">
                                <div class="message-text">"{message}"</div>
                            </div>
                        </div>
                        
                        <center>
                            <a href="mailto:{customer_email}?subject=Re: Votre demande de support - {self.shop_name}&body=Bonjour {customer_name},%0A%0ANous avons bien reçu votre demande concernant : {reason}%0A%0A" class="action-button">
                                📩 Contacter le client
                            </a>
                        </center>
                        
                        <div class="timestamp">
                            Reçu le {datetime.now().strftime("%d/%m/%Y à %H:%M")}
                        </div>
                    </div>
                    <div class="footer">
                        <div class="footer-text">
                            {self.shop_name} Support Bot - Notification Automatique
                        </div>
                    </div>
                </div>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(html, "html"))
            
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"✅ Email de transfert envoyé à {self.support_email} pour {customer_name}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur envoi email notification: {e}")
            return False
    
    async def _send_webhook_notification(
        self,
        customer_email: str,
        customer_name: str,
        reason: str,
        message: str,
        conversation_id: str,
        metadata: Optional[Dict[str, Any]],
        conversation_history: list = None,
        context_details: Dict[str, Any] = None
    ) -> bool:
        """Envoyer une notification via webhook (Slack, Discord, etc.) avec détails complets"""
        try:
            # Déterminer le format selon l'URL
            is_slack = "slack.com" in self.webhook_url
            is_discord = "discord.com" in self.webhook_url
            
            # Préparer le résumé du contexte
            context_summary = ""
            if context_details:
                if context_details.get("summary"):
                    context_summary += f"📝 {context_details['summary']}\n"
                if context_details.get("product"):
                    context_summary += f"📦 Produit: {context_details['product'].get('name', 'N/A')}\n"
                if context_details.get("order"):
                    context_summary += f"🛒 Commande: #{context_details['order'].get('id', 'N/A')}\n"
            
            # Préparer l'historique formaté
            history_text = ""
            if conversation_history:
                for msg_item in conversation_history[-5:]:  # Derniers 5 messages
                    role = "👤" if msg_item.get("role") == "user" else "🤖"
                    content = msg_item.get("content", "")[:200]  # Limite à 200 caractères
                    history_text += f"{role} {content}\n"
            
            if is_slack:
                blocks = [
                    {
                        "type": "header",
                        "text": {
                            "type": "plain_text",
                            "text": "🚨 Nouveau transfert vers conseiller"
                        }
                    },
                    {
                        "type": "section",
                        "fields": [
                            {"type": "mrkdwn", "text": f"*👤 Client:*\n{customer_name}"},
                            {"type": "mrkdwn", "text": f"*📧 Email:*\n{customer_email}"},
                            {"type": "mrkdwn", "text": f"*🎯 Raison:*\n{reason}"},
                            {"type": "mrkdwn", "text": f"*🆔 Conversation:*\n{conversation_id}"}
                        ]
                    }
                ]
                
                # Ajouter le contexte si disponible
                if context_summary:
                    blocks.append({
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*📋 Contexte Détaillé:*\n{context_summary}"
                        }
                    })
                
                # Ajouter l'historique si disponible
                if history_text:
                    blocks.append({
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*📜 Historique (derniers messages):*\n```{history_text[:1500]}```"
                        }
                    })
                
                blocks.append({
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*💬 Dernier message:*\n>{message}"
                    }
                })
                
                payload = {
                    "text": f"🚨 Transfert Support - {customer_name} ({reason})",
                    "blocks": blocks
                }
                
            elif is_discord:
                fields = [
                    {"name": "👤 Client", "value": customer_name, "inline": True},
                    {"name": "📧 Email", "value": customer_email, "inline": True},
                    {"name": "🎯 Raison du transfert", "value": reason, "inline": False}
                ]
                
                # Ajouter le contexte si disponible
                if context_summary:
                    fields.append({"name": "📋 Contexte Détaillé", "value": context_summary[:1024], "inline": False})
                
                # Ajouter l'historique si disponible
                if history_text:
                    fields.append({"name": "📜 Historique Conversation", "value": f"```{history_text[:1000]}```", "inline": False})
                
                fields.extend([
                    {"name": "💬 Dernier Message", "value": message[:1000], "inline": False},
                    {"name": "🆔 Conversation", "value": conversation_id, "inline": False}
                ])
                
                payload = {
                    "embeds": [{
                        "title": "🚨 Transfert Support Requis",
                        "color": 15158332,  # Rouge
                        "fields": fields,
                        "footer": {
                            "text": f"{self.shop_name} Support Bot"
                        },
                        "timestamp": datetime.now().isoformat()
                    }]
                }
            else:
                # Format générique JSON avec toutes les données
                payload = {
                    "type": "support_transfer",
                    "customer": {
                        "name": customer_name,
                        "email": customer_email
                    },
                    "reason": reason,
                    "message": message,
                    "conversation_id": conversation_id,
                    "metadata": metadata,
                    "context_details": context_details,
                    "conversation_history": conversation_history[-10:] if conversation_history else [],
                    "timestamp": datetime.now().isoformat()
                }
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(self.webhook_url, json=payload)
                response.raise_for_status()
            
            logger.info(f"✅ Webhook notification envoyée pour {customer_name}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur envoi webhook: {e}")
            return False


# Instance singleton
notification_service = NotificationService()
