"""
Service OTP et Session
Gère la génération d'OTP, validation et sessions JWT
"""

import os
import secrets
import hashlib
import hmac
import base64
import json
import smtplib
import logging
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from typing import Optional, Dict
from dotenv import load_dotenv

# Charger le fichier .env depuis le répertoire racine du projet
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)

# Configuration du logger
logger = logging.getLogger("uvicorn.error")


class OTPService:
    """Service pour OTP et gestion de sessions"""
    
    def __init__(self):
        self.otp_expiry_minutes = int(os.getenv("OTP_EXPIRY_MINUTES", "5"))
        self.otp_max_attempts = int(os.getenv("OTP_MAX_ATTEMPTS", "3"))
        self.session_expiry_minutes = int(os.getenv("SESSION_EXPIRY_MINUTES", "60"))
        self.jwt_secret = os.getenv("JWT_SECRET", "chariow-bot-secret-2024")
        
        # Stockage en mémoire (pour production, utiliser Redis ou PostgreSQL)
        self._otp_store: Dict[str, dict] = {}  # email -> {code, created_at, expires_at, attempts}
        self._session_store: Dict[str, dict] = {}  # token -> {email, created_at, expires_at}
        self._rate_limits: Dict[str, dict] = {}  # email -> {count, first_attempt}
        
        # Config SMTP
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
    
    def generate_otp(self) -> str:
        """Générer un code OTP à 6 chiffres"""
        return str(secrets.randbelow(900000) + 100000)
    
    def generate_jwt(self, email: str) -> str:
        """Générer un token JWT simple"""
        header = {"alg": "HS256", "typ": "JWT"}
        now = int(datetime.now().timestamp())
        payload = {
            "email": email,
            "iat": now,
            "exp": now + (self.session_expiry_minutes * 60)
        }
        
        header_b64 = base64.urlsafe_b64encode(json.dumps(header).encode()).decode().rstrip("=")
        payload_b64 = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
        
        signature = hmac.new(
            self.jwt_secret.encode(),
            f"{header_b64}.{payload_b64}".encode(),
            hashlib.sha256
        ).digest()
        signature_b64 = base64.urlsafe_b64encode(signature).decode().rstrip("=")
        
        return f"{header_b64}.{payload_b64}.{signature_b64}"
    
    def verify_jwt(self, token: str) -> Optional[str]:
        """Vérifier un token JWT et retourner l'email si valide"""
        try:
            parts = token.split(".")
            if len(parts) != 3:
                return None
            
            header_b64, payload_b64, signature_b64 = parts
            
            # Vérifier la signature
            expected_sig = hmac.new(
                self.jwt_secret.encode(),
                f"{header_b64}.{payload_b64}".encode(),
                hashlib.sha256
            ).digest()
            expected_sig_b64 = base64.urlsafe_b64encode(expected_sig).decode().rstrip("=")
            
            if not hmac.compare_digest(signature_b64, expected_sig_b64):
                return None
            
            # Décoder le payload
            padding = 4 - len(payload_b64) % 4
            payload_b64 += "=" * padding
            payload = json.loads(base64.urlsafe_b64decode(payload_b64))
            
            # Vérifier l'expiration
            if payload.get("exp", 0) < datetime.now().timestamp():
                return None
            
            return payload.get("email")
            
        except Exception as e:
            print(f"Erreur JWT: {e}")
            return None
    
    def check_rate_limit(self, email: str) -> tuple[bool, Optional[str]]:
        """Vérifier le rate limit pour l'envoi d'OTP"""
        now = datetime.now()
        
        if email in self._rate_limits:
            limit_data = self._rate_limits[email]
            first_attempt = limit_data["first_attempt"]
            
            # Reset si plus d'une heure
            if now - first_attempt > timedelta(hours=1):
                self._rate_limits[email] = {"count": 0, "first_attempt": now}
            elif limit_data["count"] >= 5:
                return False, "🚫 Trop de demandes de code. Veuillez réessayer dans 1 heure."
        
        return True, None
    
    def create_otp(self, email: str) -> tuple[bool, str, Optional[str]]:
        """Créer un nouvel OTP pour un email"""
        # Vérifier rate limit
        allowed, error_msg = self.check_rate_limit(email)
        if not allowed:
            return False, "", error_msg
        
        # Vérifier si un OTP existe déjà et n'a pas expiré
        if email in self._otp_store:
            existing = self._otp_store[email]
            if existing["expires_at"] > datetime.now():
                return True, existing["code"], "existing"
        
        # Générer nouveau code
        code = self.generate_otp()
        now = datetime.now()
        
        self._otp_store[email] = {
            "code": code,
            "created_at": now,
            "expires_at": now + timedelta(minutes=self.otp_expiry_minutes),
            "attempts": 0
        }
        
        # Mettre à jour rate limit
        if email not in self._rate_limits:
            self._rate_limits[email] = {"count": 0, "first_attempt": now}
        self._rate_limits[email]["count"] += 1
        
        return True, code, None
    
    def validate_otp(self, email: str, code: str) -> tuple[bool, Optional[str], Optional[str]]:
        """
        Valider un code OTP
        Retourne: (success, session_token, error_message)
        """
        if email not in self._otp_store:
            return False, None, "❌ Aucun code de vérification en attente. Veuillez refaire votre demande."
        
        otp_data = self._otp_store[email]
        
        # Vérifier expiration
        if otp_data["expires_at"] < datetime.now():
            del self._otp_store[email]
            return False, None, "⏰ Le code a expiré. Veuillez refaire votre demande."
        
        # Vérifier tentatives
        if otp_data["attempts"] >= self.otp_max_attempts:
            del self._otp_store[email]
            return False, None, "🚫 Trop de tentatives. Le code a été invalidé."
        
        # Vérifier le code
        if otp_data["code"] != code:
            otp_data["attempts"] += 1
            remaining = self.otp_max_attempts - otp_data["attempts"]
            if remaining <= 0:
                del self._otp_store[email]
                return False, None, "🚫 Trop de tentatives. Le code a été invalidé."
            return False, None, f"❌ Code incorrect. Il vous reste {remaining} tentative(s)."
        
        # Succès - créer session
        del self._otp_store[email]
        session_token = self.generate_jwt(email)
        
        return True, session_token, None
    
    def check_session(self, token: str, email: str) -> bool:
        """Vérifier si une session est valide pour cet email"""
        if not token:
            return False
        
        token_email = self.verify_jwt(token)
        return token_email == email
    
    async def send_otp_email(self, email: str, code: str) -> bool:
        """Envoyer le code OTP par email"""
        if not self.smtp_user or not self.smtp_password:
            logger.warning(f"⚠️ SMTP non configuré. Code OTP pour {email}: {code}")
            return True  # Mode debug
        
        try:
            msg = MIMEMultipart("alternative")
            msg["From"] = self.smtp_user
            msg["To"] = email
            msg["Subject"] = "🔐 Votre code de vérification - Support Chariow"
            
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <style>
                    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                    body {{ 
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        padding: 20px;
                        min-height: 100vh;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                    }}
                    .email-wrapper {{ 
                        max-width: 600px; 
                        width: 100%;
                        margin: 0 auto;
                    }}
                    .container {{ 
                        background: white;
                        border-radius: 20px;
                        overflow: hidden;
                        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                    }}
                    .header {{ 
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        padding: 40px 30px;
                        text-align: center;
                    }}
                    .header-icon {{
                        width: 80px;
                        height: 80px;
                        background: rgba(255,255,255,0.2);
                        border-radius: 50%;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        margin: 0 auto 20px;
                        font-size: 40px;
                    }}
                    .header h1 {{ 
                        color: white;
                        font-size: 28px;
                        font-weight: 600;
                        margin: 0;
                    }}
                    .header p {{
                        color: rgba(255,255,255,0.9);
                        font-size: 16px;
                        margin-top: 10px;
                    }}
                    .content {{ 
                        padding: 50px 40px;
                        text-align: center;
                    }}
                    .greeting {{
                        font-size: 18px;
                        color: #333;
                        margin-bottom: 15px;
                        font-weight: 500;
                    }}
                    .message {{
                        font-size: 15px;
                        color: #666;
                        margin-bottom: 35px;
                        line-height: 1.6;
                    }}
                    .code-section {{
                        margin: 35px 0;
                    }}
                    .code-label {{
                        font-size: 14px;
                        color: #888;
                        text-transform: uppercase;
                        letter-spacing: 1px;
                        margin-bottom: 15px;
                        font-weight: 600;
                    }}
                    .code-box {{ 
                        background: linear-gradient(135deg, #f8f9ff 0%, #f0f2ff 100%);
                        border: 3px solid #667eea;
                        border-radius: 16px;
                        padding: 30px;
                        margin: 0 auto;
                        max-width: 350px;
                        position: relative;
                        overflow: hidden;
                    }}
                    .code-box::before {{
                        content: '';
                        position: absolute;
                        top: -2px;
                        left: -2px;
                        right: -2px;
                        bottom: -2px;
                        background: linear-gradient(45deg, #667eea, #764ba2, #667eea);
                        border-radius: 16px;
                        opacity: 0;
                        z-index: -1;
                        animation: borderGlow 3s ease-in-out infinite;
                    }}
                    @keyframes borderGlow {{
                        0%, 100% {{ opacity: 0; }}
                        50% {{ opacity: 0.3; }}
                    }}
                    .code {{ 
                        font-size: 48px;
                        font-weight: 700;
                        letter-spacing: 12px;
                        color: #667eea;
                        font-family: 'Courier New', monospace;
                        text-shadow: 0 2px 4px rgba(102, 126, 234, 0.2);
                    }}
                    .info-box {{ 
                        background: #f8f9fa;
                        border-radius: 12px;
                        padding: 20px;
                        margin: 30px 0;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        gap: 10px;
                    }}
                    .info-box .icon {{
                        font-size: 24px;
                    }}
                    .info-box .text {{
                        font-size: 15px;
                        color: #555;
                    }}
                    .info-box .text strong {{
                        color: #667eea;
                        font-weight: 600;
                    }}
                    .warning {{ 
                        background: linear-gradient(135deg, #fff3cd 0%, #fff8e1 100%);
                        border-left: 5px solid #ff9800;
                        border-radius: 8px;
                        padding: 18px 20px;
                        margin: 25px 0;
                        text-align: left;
                        display: flex;
                        align-items: center;
                        gap: 12px;
                    }}
                    .warning .icon {{
                        font-size: 24px;
                        flex-shrink: 0;
                    }}
                    .warning .text {{
                        font-size: 14px;
                        color: #856404;
                        line-height: 1.5;
                    }}
                    .footer {{ 
                        background: #f8f9fa;
                        padding: 25px;
                        text-align: center;
                        border-top: 1px solid #e9ecef;
                    }}
                    .footer p {{
                        color: #6c757d;
                        font-size: 13px;
                        margin: 5px 0;
                    }}
                    .footer .brand {{
                        color: #667eea;
                        font-weight: 600;
                        font-size: 14px;
                    }}
                    @media only screen and (max-width: 600px) {{
                        .content {{ padding: 40px 25px; }}
                        .code {{ font-size: 36px; letter-spacing: 8px; }}
                        .header h1 {{ font-size: 24px; }}
                    }}
                </style>
            </head>
            <body>
                <div class="email-wrapper">
                    <div class="container">
                        <div class="header">
                            <div class="header-icon">🔐</div>
                            <h1>Vérification d'identité</h1>
                            <p>Sécurisez votre accès en quelques secondes</p>
                        </div>
                        <div class="content">
                            <div class="greeting">Bonjour !</div>
                            <div class="message">
                                Pour continuer et accéder à vos informations personnelles, veuillez utiliser le code de vérification ci-dessous :
                            </div>
                            
                            <div class="code-section">
                                <div class="code-label">Votre code de vérification</div>
                                <div class="code-box">
                                    <div class="code">{code}</div>
                                </div>
                            </div>
                            
                            <div class="info-box">
                                <span class="icon">⏱️</span>
                                <div class="text">
                                    Ce code expire dans <strong>5 minutes</strong>
                                </div>
                            </div>
                            
                            <div class="warning">
                                <span class="icon">⚠️</span>
                                <div class="text">
                                    <strong>Important :</strong> Ne partagez jamais ce code avec qui que ce soit. Notre équipe ne vous demandera jamais votre code de vérification.
                                </div>
                            </div>
                        </div>
                        <div class="footer">
                            <p class="brand">Chariow Support</p>
                            <p>Cet email a été envoyé automatiquement, merci de ne pas y répondre.</p>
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
            
            return True
            
        except Exception as e:
            logger.error(f"Erreur envoi email: {e}")
            logger.warning(f"⚠️ Code OTP pour {email}: {code}")
            return False


# Instance singleton
otp_service = OTPService()
