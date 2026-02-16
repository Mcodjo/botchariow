from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


class ChatRequest(BaseModel):
    """Requête entrante du widget chat"""
    email: str
    message: str
    session_token: Optional[str] = ""
    otp_code: Optional[str] = ""
    conversation_id: Optional[str] = ""


class CustomerData(BaseModel):
    """Données client récupérées de Chariow"""
    email: str
    name: str = "Client"
    first_name: str = "cher client"
    phone: Optional[str] = None
    total_orders: int = 0
    total_spent: float = 0
    registration_date: Optional[str] = None
    is_new_customer: bool = True


class Order(BaseModel):
    """Commande client"""
    id: str
    product_name: str
    status: str
    date: Optional[str] = None
    amount: float = 0
    is_free: bool = False
    access_url: Optional[str] = None
    download_url: Optional[str] = None


class License(BaseModel):
    """Licence active"""
    product: str
    license_key: str
    expires_at: Optional[str] = None


class Product(BaseModel):
    """Produit de la boutique"""
    id: str
    name: str
    description: str = ""
    price: float = 0
    currency: str = "XOF"
    checkout_url: Optional[str] = None
    is_free: bool = False


class OTPData(BaseModel):
    """Données OTP stockées"""
    email: str
    code: str
    created_at: datetime
    expires_at: datetime
    attempts: int = 0


class SessionData(BaseModel):
    """Session utilisateur"""
    email: str
    token: str
    created_at: datetime
    expires_at: datetime


class ChatResponse(BaseModel):
    """Réponse du bot"""
    status: str  # success, otp_required, otp_error, error
    type: str  # resolved, transfer, verification, validation_error
    message: str
    session_token: Optional[str] = None
    metadata: Optional[dict] = None
