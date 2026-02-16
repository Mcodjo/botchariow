"""
Bot Support Chariow - API FastAPI
Point d'entrée principal pour le chat support
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Charger le fichier .env depuis le répertoire parent
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager
from datetime import datetime
import re
import uuid

from app.models import ChatRequest, ChatResponse
from app.services import chariow_service, otp_service, groq_service, conversation_service, notification_service
from app.services.database_service import db_service
from app.admin_panel import manager, get_admin_html, notify_admin_panel


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestion du cycle de vie de l'application"""
    # Démarrage
    await db_service.connect()
    
    # Récupérer dynamiquement le nom de la boutique depuis l'API Chariow
    shop_info = await chariow_service.get_shop_info()
    if shop_info.get("name"):
        groq_service.shop_name = shop_info["name"]
        notification_service.shop_name = shop_info["name"]
        print(f"🏪 Boutique connectée: {shop_info['name']}")
    
    # Charger les transferts en attente depuis la DB
    if db_service.is_connected:
        pending = await db_service.get_pending_transfers()
        for t in pending:
            manager.pending_transfers.append({
                "id": t["id"],
                "customer_email": t["customer_email"],
                "customer_name": t["customer_name"],
                "reason": t["reason"],
                "message": t["message"],
                "timestamp": t["created_at"].isoformat() if t.get("created_at") else datetime.now().isoformat()
            })
    
    yield
    
    # Arrêt
    await db_service.disconnect()

app = FastAPI(
    title="Chariow Support Bot API",
    description="API autonome pour le bot support Chariow avec OTP et IA",
    version="2.0.0",
    lifespan=lifespan
)

# Configuration CORS pour le widget
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En production, limiter aux domaines autorisés
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def is_valid_email(email: str) -> bool:
    """Vérifier si l'email est valide"""
    return bool(email and "@" in email and "." in email)


def is_valid_otp_code(code: str) -> bool:
    """Vérifier si le code OTP est au bon format"""
    return bool(code and len(code) == 6 and code.isdigit())


@app.get("/")
async def root():
    """Endpoint de santé"""
    return {
        "status": "online",
        "service": "Chariow Support Bot",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat()
    }


@app.get("/health")
async def health_check():
    """Vérification de santé détaillée"""
    return {
        "status": "healthy",
        "services": {
            "chariow_api": "configured",
            "groq_ai": "configured",
            "otp_service": "active"
        }
    }


@app.get("/api/stats")
async def get_dashboard_stats():
    """
    Récupérer les statistiques réelles du bot et de Chariow
    """
    try:
        # Stats depuis PostgreSQL si connecté
        if db_service.is_connected:
            db_stats = await db_service.get_dashboard_stats()
            
            # Enrichir avec les données Chariow
            customers_raw = await chariow_service.list_customers(per_page=100)
            total_customers = len(customers_raw.get("data", [])) if customers_raw else 0
            
            return {
                "status": "success",
                "stats": {
                    "totalCustomers": total_customers,
                    "activeConversations": db_stats.get("activeConversations", 0),
                    "pendingTransfers": db_stats.get("pendingTransfers", 0),
                    "resolvedToday": db_stats.get("resolvedToday", 0),
                    "otpSentToday": db_stats.get("otpSentToday", 0),
                    "totalMessagesToday": db_stats.get("totalMessagesToday", 0),
                    "timestamp": datetime.now().isoformat()
                },
                "database": "connected"
            }
        
        # Fallback mémoire si pas de DB
        customers_raw = await chariow_service.list_customers(per_page=100)
        total_customers = len(customers_raw.get("data", [])) if customers_raw else 0
        
        return {
            "status": "success",
            "stats": {
                "totalCustomers": total_customers,
                "activeConversations": len(conversation_service.conversations),
                "pendingTransfers": len(manager.pending_transfers),
                "resolvedToday": 0,
                "otpSentToday": 0,
                "timestamp": datetime.now().isoformat()
            },
            "database": "disconnected"
        }
    except Exception as e:
        return {
            "status": "error",
            "stats": {
                "totalCustomers": 0,
                "activeConversations": 0,
                "pendingTransfers": 0,
                "otpSentToday": 0,
                "timestamp": datetime.now().isoformat()
            },
            "error": str(e)
        }


@app.post("/webhook/support-chat", response_model=ChatResponse)
async def support_chat(request: ChatRequest):
    """
    Endpoint principal du chat support
    Compatible avec le widget React existant
    """
    
    email = request.email.strip().lower() if request.email else ""
    message = request.message.strip() if request.message else ""
    session_token = request.session_token or ""
    otp_code = request.otp_code or ""
    conversation_id = request.conversation_id or f"conv_{int(datetime.now().timestamp())}"
    
    # ========================================
    # ÉTAPE 1: Message d'accueil si pas d'email
    # ========================================
    if not email or not is_valid_email(email):
        # Vérifier si c'est le premier message (accueil) ou si on demande l'email
        is_greeting = message.lower() in ["", "bonjour", "salut", "hello", "hi", "coucou", "bonsoir"] or not email
        
        greeting_message = f"""Bonjour et bienvenue ! 👋💜

Je suis l'assistant support de {groq_service.shop_name}. Je suis là pour vous aider !

📎 Pour accéder à vos commandes, licences ou pour toute demande, j'ai besoin de vérifier votre identité.

📧 **Quel est votre email ?** (celui utilisé lors de vos achats)"""
        
        return ChatResponse(
            status="awaiting_email",
            type="welcome",
            message=greeting_message,
            metadata={
                "step": "email_required",
                "conversation_id": conversation_id,
                "timestamp": datetime.now().isoformat()
            }
        )
    
    # ========================================
    # ÉTAPE 2: Vérification de session existante
    # ========================================
    has_valid_session = otp_service.check_session(session_token, email)
    
    if has_valid_session:
        # Session valide → Traiter directement la demande
        return await process_chat_request(email, message, session_token, conversation_id)
    
    # ========================================
    # ÉTAPE 3: Validation d'un code OTP fourni
    # ========================================
    if is_valid_otp_code(otp_code):
        success, new_session_token, error_msg = otp_service.validate_otp(email, otp_code)
        
        if success:
            # OTP validé → Traiter la demande avec la nouvelle session
            return await process_chat_request(email, message, new_session_token, conversation_id)
        else:
            # OTP invalide
            return ChatResponse(
                status="otp_error",
                type="verification_failed",
                message=error_msg or "❌ Code de vérification incorrect.",
                metadata={
                    "conversation_id": conversation_id,
                    "timestamp": datetime.now().isoformat()
                }
            )
    
    # ========================================
    # ÉTAPE 4: Vérifier si le client existe dans Chariow
    # ========================================
    customer_raw = await chariow_service.get_customer_by_email(email)
    
    # Vérifier si le client existe (a des données ou des commandes)
    customer_exists = bool(
        customer_raw and (
            customer_raw.get("customer") or 
            customer_raw.get("name") or 
            customer_raw.get("orders") or
            customer_raw.get("id")
        )
    )
    
    if not customer_exists:
        # Client non trouvé → Proposer les produits de manière accueillante
        products_raw = await chariow_service.list_products(per_page=10)
        products = chariow_service.format_products(products_raw)
        
        # Construire le message accueillant avec les produits
        message_parts = [
            f"Merci d'avoir partagé votre email ! 😊",
            "",
            f"Je ne trouve pas encore de compte associé à **{email}** dans notre boutique.",
            "",
            "💡 **Deux possibilités :**",
            "1. Si vous avez déjà acheté chez nous, vérifiez que c'est bien le même email",
            "2. Si vous êtes nouveau, découvrez nos produits ci-dessous !",
            "",
            "🌟 **Nos produits disponibles :**",
            ""
        ]
        
        if products:
            for i, product in enumerate(products[:6], 1):
                price_text = "GRATUIT 🎁" if product["is_free"] else f"{product['price']} {product['currency']}"
                checkout_link = product.get("checkout_url", "")
                
                product_line = f"📦 **{product['name']}** - {price_text}"
                if checkout_link:
                    product_line += f"\n   🛒 [Acheter maintenant]({checkout_link})"
                
                message_parts.append(product_line)
                message_parts.append("")
        else:
            message_parts.append("(Produits non disponibles pour le moment)")
        
        message_parts.extend([
            "---",
            "❓ Des questions sur un produit ? Je suis là pour vous renseigner !",
            "💬 Vous pouvez aussi réessayer avec un autre email si vous avez déjà un compte."
        ])
        
        return ChatResponse(
            status="info",
            type="product_catalog",
            message="\n".join(message_parts),
            metadata={
                "type": "new_customer",
                "email_checked": email,
                "products_count": len(products),
                "conversation_id": conversation_id,
                "timestamp": datetime.now().isoformat()
            }
        )
    
    # ========================================
    # ÉTAPE 5: Client existe → Envoyer un code OTP
    # ========================================
    success, code, error_or_status = otp_service.create_otp(email)
    
    if not success:
        # Rate limited ou erreur
        return ChatResponse(
            status="error",
            type="rate_limit",
            message=error_or_status or "🚫 Veuillez réessayer plus tard.",
            metadata={
                "conversation_id": conversation_id,
                "timestamp": datetime.now().isoformat()
            }
        )
    
    # Envoyer l'email (ou logger en mode debug)
    if error_or_status == "existing":
        # Un code existe déjà
        return ChatResponse(
            status="otp_pending",
            type="verification",
            message=f"📧 Un code de vérification a déjà été envoyé à votre email.\n\n✏️ Entrez ce code à 6 chiffres pour continuer.\n\n⏳ Si vous ne l'avez pas reçu, attendez quelques minutes.",
            metadata={
                "email_sent_to": email,
                "conversation_id": conversation_id,
                "timestamp": datetime.now().isoformat()
            }
        )
    
    # Nouveau code généré → envoyer par email
    await otp_service.send_otp_email(email, code)
    
    return ChatResponse(
        status="otp_required",
        type="verification",
        message=f"🔐 Pour accéder à vos informations personnelles, je dois vérifier votre identité.\n\n📧 Un code de vérification vient d'être envoyé à {email}\n\n✏️ Entrez ce code à 6 chiffres dans le chat pour continuer.\n\n⏱️ Le code expire dans 5 minutes.",
        metadata={
            "requires_otp": True,
            "email_sent_to": email,
            "conversation_id": conversation_id,
            "timestamp": datetime.now().isoformat()
        }
    )


async def process_chat_request(
    email: str,
    message: str,
    session_token: str,
    conversation_id: str
) -> ChatResponse:
    """
    Traiter une demande de chat avec session valide
    Récupérer les données client et générer une réponse IA
    """
    
    # ========================================
    # Récupérer les données de Chariow
    # ========================================
    
    # Récupérer données client
    customer_raw = await chariow_service.get_customer_by_email(email)
    customer_data = chariow_service.format_customer_data(customer_raw, email)
    
    # Récupérer produits de la boutique
    products_raw = await chariow_service.list_products()
    products = chariow_service.format_products(products_raw)
    
    customer = customer_data["customer"]
    orders = customer_data["orders"]
    licenses = customer_data["licenses"]
    
    # Générer des recommandations (produits non achetés)
    purchased_ids = [o.get("id") for o in orders]
    recommendations = [p for p in products if p.get("id") not in purchased_ids][:3]
    
    # ========================================
    # Récupérer l'historique de conversation
    # ========================================
    conversation_history = conversation_service.get_history(conversation_id)
    
    # ========================================
    # Générer la réponse IA
    # ========================================
    
    ai_result = await groq_service.generate_response(
        message=message,
        customer=customer,
        orders=orders,
        licenses=licenses,
        products=products,
        recommendations=recommendations,
        conversation_history=conversation_history
    )
    
    # ========================================
    # Sauvegarder dans l'historique
    # ========================================
    conversation_service.add_message(conversation_id, "user", message)
    conversation_service.add_message(conversation_id, "assistant", ai_result["response"])
    
    # Sauvegarder en base de données
    if db_service.is_connected:
        # Créer ou mettre à jour la conversation
        await db_service.create_conversation(
            conversation_id=conversation_id,
            email=email,
            customer_name=customer.get("name", customer.get("first_name")),
            customer_id=customer.get("id")
        )
        # Sauvegarder les messages
        await db_service.save_message(conversation_id, "user", message)
        await db_service.save_message(
            conversation_id, "assistant", ai_result["response"],
            tokens_used=ai_result.get("tokens_used", 0)
        )
    
    # ========================================
    # Construire la réponse finale
    # ========================================
    
    response_type = "resolved" if ai_result["status"] == "resolved" else "transfer"
    response_message = ai_result["response"]
    
    if ai_result["status"] == "transfer":
        transfer_reason = ai_result.get("transfer_reason", "demande nécessitant une assistance humaine")
        customer_name = customer.get("name", customer.get("first_name", "Client"))
        customer_id = customer.get("id")
        
        # Sauvegarder le transfert en base de données
        transfer_id = None
        if db_service.is_connected:
            transfer_id = await db_service.create_transfer(
                customer_email=email,
                customer_name=customer_name,
                customer_id=customer_id,
                reason=transfer_reason,
                message=message,
                conversation_id=conversation_id
            )
        
        # Créer les données du transfert pour notification
        transfer_data = {
            "id": transfer_id or f"transfer_{uuid.uuid4().hex[:8]}",
            "customer_email": email,
            "customer_name": customer_name,
            "reason": transfer_reason,
            "message": message,
            "conversation_id": conversation_id,
            "timestamp": datetime.now().isoformat(),
            "metadata": {
                "orders_count": len(orders),
                "total_spent": customer.get("total_spent", 0),
                "has_licenses": len(licenses) > 0
            }
        }
        
        # Construire le contexte détaillé pour le support humain
        context_details = {
            "summary": ai_result.get("context_summary", f"Le client demande: {transfer_reason}"),
            "actions_tried": ai_result.get("actions_tried", ["Vérification de l'identité via OTP", "Consultation des commandes et licences"])
        }
        
        # Ajouter le produit concerné si identifié par l'IA
        if ai_result.get("product_name"):
            product_name = ai_result["product_name"]
            # Chercher le produit par nom dans les commandes ou produits
            concerned_product = next((p for p in products if product_name.lower() in p.get("name", "").lower()), None)
            if concerned_product:
                context_details["product"] = {
                    "id": concerned_product.get("id"),
                    "name": concerned_product.get("name"),
                    "price": concerned_product.get("price")
                }
            else:
                # Chercher dans les commandes
                for order in orders:
                    if product_name.lower() in (order.get("product_name", "") or "").lower():
                        context_details["product"] = {
                            "name": order.get("product_name", product_name),
                            "price": order.get("total")
                        }
                        break
                else:
                    context_details["product"] = {"name": product_name}
        
        # Ajouter la commande concernée si identifiée par l'IA
        if ai_result.get("order_id"):
            order_ref = ai_result["order_id"].replace("#", "").strip()
            concerned_order = next((o for o in orders if str(o.get("id")) == order_ref or str(o.get("number")) == order_ref), None)
            if concerned_order:
                context_details["order"] = {
                    "id": concerned_order.get("id"),
                    "date": concerned_order.get("date"),
                    "total": concerned_order.get("total"),
                    "status": concerned_order.get("status")
                }
            else:
                context_details["order"] = {"id": ai_result["order_id"]}
        
        # Ajouter la licence concernée si identifiée
        if ai_result.get("license_id"):
            license_id = ai_result["license_id"]
            concerned_license = next((l for l in licenses if str(l.get("id")) == str(license_id)), None)
            if concerned_license:
                context_details["license"] = {
                    "id": concerned_license.get("id"),
                    "product": concerned_license.get("product_name"),
                    "expiry": concerned_license.get("expiry_date")
                }
        
        # Notifier l'équipe support (email/webhook) avec tous les détails
        await notification_service.notify_transfer(
            customer_email=email,
            customer_name=customer_name,
            reason=transfer_reason,
            message=message,
            conversation_id=conversation_id,
            metadata=transfer_data["metadata"],
            conversation_history=conversation_history,
            context_details=context_details
        )
        
        # Notifier le panel admin en temps réel
        await notify_admin_panel(transfer_data)
        
        response_message += f"\n\n---\n\n💬 Transfert vers un conseiller\n\nVotre demande ({transfer_reason}) nécessite l'intervention d'un membre de notre équipe. Un conseiller vous contactera très rapidement pour vous aider.\n\nMerci pour votre patience ! 💜"
    
    return ChatResponse(
        status="success",
        type=response_type,
        message=response_message,
        session_token=session_token,
        metadata={
            "resolved_automatically": ai_result["status"] == "resolved",
            "transfer_reason": ai_result.get("transfer_reason", "") if ai_result["status"] == "transfer" else None,
            "conversation_id": conversation_id,
            "timestamp": datetime.now().isoformat(),
            "identity_verified": True,
            "ai_model": "llama-3.3-70b-versatile",
            "tokens_used": ai_result.get("tokens_used", 0),
            "customer_name": customer.get("first_name", ""),
            "orders_count": len(orders)
        }
    )


# ========================================
# PANEL D'ADMINISTRATION
# ========================================

@app.get("/admin", response_class=HTMLResponse)
async def admin_panel():
    """Interface d'administration pour gérer les transferts"""
    return get_admin_html()


# ========================================
# API TRANSFERTS
# ========================================

@app.get("/api/transfers/pending")
async def get_pending_transfers():
    """Récupérer les transferts en attente"""
    if db_service.is_connected:
        transfers = await db_service.get_pending_transfers()
        return {
            "status": "success",
            "transfers": [
                {
                    "id": t["id"],
                    "customer_email": t["customer_email"],
                    "customer_name": t["customer_name"],
                    "reason": t["reason"],
                    "message": t["message"],
                    "urgency": t.get("urgency", "normal"),
                    "timestamp": t["created_at"].isoformat() if t.get("created_at") else None
                }
                for t in transfers
            ]
        }
    
    # Fallback mémoire
    return {
        "status": "success",
        "transfers": manager.pending_transfers
    }


@app.get("/api/transfers/history")
async def get_transfer_history():
    """Récupérer l'historique des transferts résolus"""
    if db_service.is_connected:
        history = await db_service.get_transfer_history(limit=50)
        return {
            "status": "success",
            "history": [
                {
                    "id": t["id"],
                    "customer_email": t["customer_email"],
                    "customer_name": t["customer_name"],
                    "reason": t["reason"],
                    "resolvedAt": t["resolved_at"].isoformat() if t.get("resolved_at") else None,
                    "createdAt": t["created_at"].isoformat() if t.get("created_at") else None
                }
                for t in history
            ]
        }
    
    return {"status": "success", "history": []}


@app.post("/api/transfers/{transfer_id}/resolve")
async def resolve_transfer(transfer_id: int, notes: str = None):
    """Marquer un transfert comme résolu"""
    if db_service.is_connected:
        success = await db_service.resolve_transfer(transfer_id, notes)
        if success:
            # Retirer de la liste en mémoire
            manager.pending_transfers = [t for t in manager.pending_transfers if t.get("id") != transfer_id]
            return {"status": "success", "message": "Transfert résolu"}
        return {"status": "error", "message": "Transfert non trouvé"}
    
    # Fallback mémoire
    manager.pending_transfers = [t for t in manager.pending_transfers if t.get("id") != transfer_id]
    return {"status": "success", "message": "Transfert résolu (mémoire)"}


# ========================================
# API CONFIGURATION
# ========================================

@app.get("/api/config")
async def get_bot_config():
    """Récupérer la configuration du bot"""
    if db_service.is_connected:
        config = await db_service.get_config()
        return {"status": "success", "config": config}
    return {"status": "success", "config": {}}


@app.post("/api/config")
async def update_bot_config(config: dict):
    """Mettre à jour la configuration du bot"""
    if db_service.is_connected:
        for key, value in config.items():
            await db_service.set_config(key, str(value))
        return {"status": "success", "message": "Configuration mise à jour"}
    return {"status": "error", "message": "Base de données non connectée"}


@app.websocket("/admin/ws")
async def admin_websocket(websocket: WebSocket):
    """WebSocket pour les notifications en temps réel du panel admin"""
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            
            # Gérer les actions depuis le panel
            if data.get("action") == "update_status":
                await manager.update_transfer_status(
                    transfer_id=data.get("transfer_id"),
                    status=data.get("status"),
                    agent_name=data.get("agent_name")
                )
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# Point d'entrée pour uvicorn
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5678)
