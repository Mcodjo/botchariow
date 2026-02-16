"""
Service pour interagir avec l'API REST Chariow
Documentation: https://chariow.dev/api-reference/introduction
Récupère les données clients, ventes, licences et produits
"""

import httpx
import os
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv

# Charger le fichier .env depuis le répertoire racine du projet
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)

logger = logging.getLogger("uvicorn.error")


class ChariowService:
    """Service pour communiquer avec l'API REST Chariow"""
    
    def __init__(self):
        # API REST Chariow
        self.api_url = "https://api.chariow.com/v1"
        self.api_key = os.getenv("CHARIOW_API_KEY", "")
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        # Cache pour les infos de la boutique
        self._shop_info_cache = None
    
    async def get_shop_info(self) -> Dict[str, Any]:
        """
        Récupérer les informations de la boutique depuis l'API Chariow
        Utilise un cache pour éviter les appels répétés
        """
        if self._shop_info_cache:
            return self._shop_info_cache
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.api_url}/shop",
                    headers=self.headers
                )
                response.raise_for_status()
                data = response.json()
                
                shop_data = data.get("data", data)
                
                self._shop_info_cache = {
                    "name": shop_data.get("name", shop_data.get("shop_name", "Chariow")),
                    "slug": shop_data.get("slug", ""),
                    "email": shop_data.get("email", ""),
                    "description": shop_data.get("description", ""),
                    "currency": shop_data.get("currency", "XOF"),
                    "url": shop_data.get("url", shop_data.get("website", ""))
                }
                
                logger.info(f"Boutique récupérée: {self._shop_info_cache['name']}")
                return self._shop_info_cache
                
        except Exception as e:
            logger.warning(f"⚠️ Impossible de récupérer les infos boutique: {e}")
            # Fallback sur la variable d'environnement
            return {
                "name": os.getenv("SHOP_NAME", "Chariow"),
                "slug": "",
                "email": "",
                "description": "",
                "currency": "XOF",
                "url": ""
            }
    
    def get_shop_name_sync(self) -> str:
        """Récupérer le nom de la boutique depuis le cache"""
        if self._shop_info_cache:
            return self._shop_info_cache.get("name", "Chariow")
        return os.getenv("SHOP_NAME", "Chariow")
    
    async def _get(self, endpoint: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Faire une requête GET à l'API Chariow"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.api_url}{endpoint}",
                    headers=self.headers,
                    params=params
                )
                response.raise_for_status()
                data = response.json()
                
                # L'API retourne directement { "data": [...], "pagination": {...} }
                # ou { "message": "success", "data": {...} }
                if "data" in data:
                    return data
                elif data.get("message") == "success":
                    return data.get("data", {})
                else:
                    logger.warning(f"Chariow API: {data.get('errors', [])}")
                    return {}
                
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                logger.info(f"Chariow: Ressource non trouvée")
            else:
                logger.error(f"Erreur HTTP Chariow: {e}")
            return {}
        except Exception as e:
            logger.error(f"Erreur Chariow: {e}")
            return {}
    
    async def search_customer_by_email(self, email: str) -> Dict[str, Any]:
        """
        Rechercher un client par email
        Utilise le paramètre search de l'endpoint /customers
        """
        result = await self._get("/customers", {"search": email, "per_page": 5})
        
        # result contient { "data": [...], "pagination": {...} }
        customers = result.get("data", [])
        
        logger.info(f"Recherche client {email}: {len(customers)} résultat(s)")
        
        if customers and len(customers) > 0:
            # Vérifier que l'email correspond exactement
            for customer in customers:
                if customer.get("email", "").lower() == email.lower():
                    logger.info(f"Client trouvé: {customer.get('name')}")
                    return customer
        
        return {}
    
    async def list_customers(self, per_page: int = 100) -> Dict[str, Any]:
        """
        Récupérer la liste de tous les clients
        Retourne { "data": [...], "pagination": {...} }
        """
        result = await self._get("/customers", {"per_page": per_page})
        logger.info(f"Clients récupérés: {len(result.get('data', []))} clients")
        return result
    
    async def get_customer_sales(self, customer_id: str) -> List[Dict[str, Any]]:
        """
        Récupérer les ventes d'un client
        """
        result = await self._get("/sales", {"per_page": 50})
        
        sales = result.get("data", [])
        
        # Filtrer les ventes par customer_id
        customer_sales = [
            sale for sale in sales 
            if sale.get("customer", {}).get("id") == customer_id
        ]
        
        return customer_sales
    
    async def list_products(self, per_page: int = 20) -> List[Dict[str, Any]]:
        """Récupérer la liste des produits de la boutique"""
        result = await self._get("/products", {"per_page": per_page})
        
        # Filtrer uniquement les produits publiés
        all_products = result.get("data", [])
        published_products = [p for p in all_products if p.get("status") == "published"]
        
        logger.info(f"Produits récupérés: {len(published_products)} publiés sur {len(all_products)} total")
        
        return published_products
    
    async def list_licenses(self, customer_email: str = None) -> List[Dict[str, Any]]:
        """Récupérer les licences (filtrées par email si fourni)"""
        params = {"per_page": 50}
        if customer_email:
            params["search"] = customer_email
        
        result = await self._get("/licenses", params)
        
        return result.get("data", [])
    
    async def get_customer_by_email(self, email: str) -> Dict[str, Any]:
        """
        Récupérer toutes les données d'un client par email:
        - Infos client
        - Ses ventes/commandes
        - Ses licences
        """
        # 1. Chercher le client
        customer = await self.search_customer_by_email(email)
        
        if not customer:
            return {}
        
        customer_id = customer.get("id")
        
        # 2. Récupérer ses ventes/commandes
        sales = await self.get_customer_sales(customer_id) if customer_id else []
        
        # 3. Récupérer ses licences
        licenses = await self.list_licenses(email)
        
        return {
            "customer": customer,
            "orders": sales,
            "licenses": licenses
        }
    
    def format_customer_data(self, raw_data: Dict[str, Any], email: str) -> Dict[str, Any]:
        """Formater les données client pour le bot"""
        if not raw_data or not raw_data.get("customer"):
            return {
                "customer": {
                    "email": email,
                    "name": "Client",
                    "first_name": "cher client",
                    "phone": None,
                    "total_orders": 0,
                    "total_spent": 0,
                    "registration_date": None,
                    "is_new_customer": True
                },
                "orders": [],
                "licenses": []
            }
        
        customer_raw = raw_data.get("customer", {})
        
        # Extraire le nom
        full_name = customer_raw.get("name", "")
        first_name = customer_raw.get("first_name", full_name.split(" ")[0] if full_name else "cher client")
        
        # Calculer le total dépensé à partir des ventes
        orders_raw = raw_data.get("orders", [])
        total_spent = sum(
            float(order.get("amount", {}).get("value", 0) or order.get("total", 0) or 0)
            for order in orders_raw
        )
        
        # Formater le client
        customer = {
            "email": customer_raw.get("email", email),
            "name": full_name or "Client",
            "first_name": first_name,
            "phone": customer_raw.get("phone", {}).get("number") if isinstance(customer_raw.get("phone"), dict) else customer_raw.get("phone"),
            "total_orders": len(orders_raw),
            "total_spent": total_spent,
            "registration_date": customer_raw.get("created_at"),
            "is_new_customer": len(orders_raw) == 0
        }
        
        # Formater les commandes/ventes
        orders = []
        for sale in orders_raw[:10]:
            # Extraire le nom du produit
            product = sale.get("product", {})
            product_name = product.get("name", "Produit") if isinstance(product, dict) else "Produit"
            
            # Extraire le montant
            amount_data = sale.get("amount", {})
            if isinstance(amount_data, dict):
                amount = float(amount_data.get("value", 0) or 0)
            else:
                amount = float(sale.get("total", 0) or 0)
            
            orders.append({
                "id": sale.get("id", ""),
                "product_name": product_name,
                "status": sale.get("status", "completed"),
                "date": sale.get("created_at"),
                "amount": amount,
                "is_free": amount == 0,
                "access_url": sale.get("access_url") or sale.get("download_url"),
                "download_url": sale.get("download_url")
            })
        
        # Formater les licences
        licenses_raw = raw_data.get("licenses", [])
        licenses = []
        for lic in licenses_raw:
            if lic.get("status") in ["active", "valid"]:
                licenses.append({
                    "product": lic.get("product", {}).get("name", "Produit") if isinstance(lic.get("product"), dict) else "Produit",
                    "license_key": lic.get("key", lic.get("license_key", "")),
                    "expires_at": lic.get("expires_at")
                })
        
        return {
            "customer": customer,
            "orders": orders,
            "licenses": licenses
        }
    
    def format_products(self, products_raw: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Formater les produits pour le bot"""
        products = []
        for p in products_raw[:15]:
            # Extraire le prix
            price_data = p.get("pricing", {}).get("current_price", {})
            if isinstance(price_data, dict):
                price = float(price_data.get("value", 0) or 0)
                currency = price_data.get("currency", "XOF")
            else:
                # Fallback pour ancienne structure
                price_data = p.get("price", {})
                if isinstance(price_data, dict):
                    price = float(price_data.get("value", 0) or 0)
                    currency = price_data.get("currency", "XOF")
                else:
                    price = float(p.get("price", 0) or 0)
                    currency = "XOF"
            
            # Construire l'URL de checkout avec le slug
            slug = p.get("slug", "")
            checkout_url = f"https://buy.chariow.com/p/{slug}" if slug else ""
            
            products.append({
                "id": p.get("id", ""),
                "name": p.get("name", p.get("title", "Produit")),
                "description": (p.get("description", p.get("excerpt", ""))[:100] if p.get("description") or p.get("excerpt") else ""),
                "price": price,
                "currency": currency,
                "checkout_url": checkout_url,
                "is_free": price == 0,
                "status": p.get("status", "draft")
            })
        return products


# Instance singleton
chariow_service = ChariowService()
