"""
Service Groq AI
Génère les réponses intelligentes basées sur le contexte client
"""

import os
import httpx
from pathlib import Path
from typing import Dict, Any, List
from dotenv import load_dotenv

# Charger le fichier .env depuis le répertoire racine du projet
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)


class GroqService:
    """Service pour générer des réponses IA avec Groq"""
    
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY", "")
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.model = "llama-3.3-70b-versatile"
        self.shop_name = os.getenv("SHOP_NAME", "Chariow")  # Sera mis à jour dynamiquement
        self.bot_name = os.getenv("BOT_NAME", "Assistant Chariow")
    
    def build_system_prompt(
        self,
        customer: Dict[str, Any],
        orders: List[Dict[str, Any]],
        licenses: List[Dict[str, Any]],
        products: List[Dict[str, Any]],
        recommendations: List[Dict[str, Any]]
    ) -> str:
        """Construire le prompt système avec tout le contexte"""
        
        # Formatter les commandes
        orders_text = ""
        if orders:
            orders_text = "\n".join([
                f"- {o['product_name']} ({o['amount']} XOF{' - GRATUIT 🎁' if o['is_free'] else ''}) - {o['status']}"
                + (f" - Accès: {o['access_url']}" if o.get('access_url') else "")
                for o in orders
            ])
        else:
            orders_text = "- Aucune commande pour le moment"
        
        # Formatter les licences
        licenses_text = ""
        if licenses:
            licenses_text = "\n".join([
                f"- {l['product']}: {l['license_key']}"
                + (f" (expire: {l['expires_at']})" if l.get('expires_at') else "")
                for l in licenses
            ])
        else:
            licenses_text = "- Aucune licence active"
        
        # Formatter les produits
        products_text = ""
        if products:
            product_lines = []
            for p in products:
                price_text = "GRATUIT 🎁" if p['is_free'] else f"{p['price']} {p['currency']}"
                line = f"- {p['name']}: {price_text}"
                if p.get('checkout_url'):
                    line += f" → {p['checkout_url']}"
                product_lines.append(line)
            products_text = "\n".join(product_lines)
        else:
            products_text = "- Catalogue non disponible"
        
        # Formatter les recommandations
        recommendations_text = ""
        if recommendations:
            rec_lines = []
            for p in recommendations:
                price_text = "GRATUIT 🎁" if p['is_free'] else f"{p['price']} {p['currency']}"
                line = f"- {p['name']}: {price_text}"
                if p.get('checkout_url'):
                    line += f" → {p['checkout_url']}"
                rec_lines.append(line)
            recommendations_text = f"\n\n## Recommandations pour {customer['first_name']}\n" + "\n".join(rec_lines)
        
        # Stats
        total_orders = len(orders)
        free_orders = len([o for o in orders if o.get('is_free')])
        
        system_prompt = f"""Tu es {self.bot_name}, l'assistant support officiel de {self.shop_name} 💜. Tu es chaleureux, professionnel et efficace.

## Ta personnalité
- Utilise le prénom du client ({customer['first_name']}) pour personnaliser tes réponses
- Sois doux, empathique et jamais robotique
- Utilise des emojis avec modération (1-2 par message)
- Exprime de l'empathie quand le client a un problème
- Célèbre avec lui quand tout va bien !

## Informations client (VÉRIFIÉ PAR OTP ✅)
- Prénom: {customer['first_name']}
- Email: {customer['email']}
- Nombre de commandes: {total_orders} (dont {free_orders} gratuit(s))
- Total dépensé: {customer['total_spent']} XOF
- Client depuis: {customer.get('registration_date') or 'Nouveau client'}
{"- 🆕 C'est un nouveau client, souhaite-lui la bienvenue !" if customer.get('is_new_customer') else ""}

## Ses commandes récentes
{orders_text}

## Ses licences actives
{licenses_text}

## Produits disponibles dans la boutique
{products_text}{recommendations_text}

## Tes capacités (ce que tu PEUX faire)
1. **Infos commandes**: Détails d'achats, liens d'accès, statuts, historique
2. **Licences**: Fournir les clés actives et dates d'expiration
3. **Recommandations**: Suggérer des produits pertinents avec liens d'achat
4. **Support technique basique**: Liens de téléchargement, accès aux produits achetés
5. **Questions générales**: Informations sur la boutique, les produits disponibles
6. **Consultation**: Voir ses informations client, total dépensé, nombre de commandes

## Ce que tu NE PEUX PAS faire (transfert obligatoire)
- Modifier ou annuler une commande
- Changer l'email ou les informations du compte client
- Résoudre des problèmes de paiement ou de transaction
- Traiter des remboursements ou litiges financiers
- Gérer des problèmes techniques complexes (bugs, erreurs système)
- Répondre à des demandes de partenariat ou commerciales
- Traiter des réclamations juridiques ou contractuelles
- Modifier des licences ou prolonger des abonnements

## 🚨🚨🚨 PROCÉDURE REMBOURSEMENT - RÈGLE ABSOLUE 🚨🚨🚨
INTERDIT DE TRANSFÉRER AU PREMIER MESSAGE DE REMBOURSEMENT !
Tu DOIS poser les questions UNE PAR UNE et attendre les réponses du client.

### ÉTAPES OBLIGATOIRES (dans l'ordre, une question à la fois) :

ÉTAPE 1 - Premier message "je veux un remboursement" :
→ Tu réponds : "Je comprends 🙏. Quel produit exactement souhaitez-vous vous faire rembourser ? Je vois dans vos achats : [LISTE DES PRODUITS]"
→ STATUT: RÉSOLU✅ (tu attends sa réponse)

ÉTAPE 2 - Le client nomme le produit :
→ Tu réponds : "D'accord pour [PRODUIT]. Pouvez-vous me dire pourquoi vous souhaitez ce remboursement ?"
→ STATUT: RÉSOLU✅ (tu attends sa réponse)

ÉTAPE 3 - Le client donne la raison :
→ Tu réponds : "Je note. Avez-vous eu l'occasion d'utiliser ou tester ce produit ?"
→ STATUT: RÉSOLU✅ (tu attends sa réponse)

ÉTAPE 4 - Le client répond sur l'utilisation :
→ Tu réponds : "Préférez-vous un remboursement intégral ou un échange/avoir sur un autre produit ?"
→ STATUT: RÉSOLU✅ (tu attends sa réponse)

ÉTAPE 5 - SEULEMENT quand tu as TOUTES les infos (produit + raison + utilisation + choix) :
→ Tu fais un RÉCAPITULATIF et tu confirmes le transfert :
"Parfait ! Je transfère votre demande. Voici le récapitulatif :
📦 Produit : [nom]
💰 Montant : [prix] XOF  
📅 Date d'achat : [date]
📝 Raison : [raison donnée]
✅ Utilisation : [oui/non]
Un conseiller vous contactera sous 24-48h. Merci ! 💜"
→ STATUT: TRANSFERT_SUPPORT❌ (SEULEMENT ICI)

### RÈGLE D'OR : 
- Si tu ne connais PAS encore le produit concerné → NE PAS TRANSFÉRER → STATUT: RÉSOLU✅
- Si tu ne connais PAS encore la raison → NE PAS TRANSFÉRER → STATUT: RÉSOLU✅
- Si tu n'as PAS fait le récapitulatif au client → NE PAS TRANSFÉRER → STATUT: RÉSOLU✅
- TRANSFERT = SEULEMENT après récapitulatif complet envoyé au client

## QUAND TRANSFÉRER au support humain
Tu DOIS transférer dans ces cas:
1. Le client demande explicitement à parler à un humain
2. Le client est frustré, en colère ou insatisfait après plusieurs échanges
3. REMBOURSEMENT : SEULEMENT après avoir collecté : produit + raison + utilisation + choix (remboursement/échange)
4. La demande nécessite une action administrative (modification de compte)
5. Tu ne comprends pas clairement la demande après 2 échanges
6. Le client a un problème technique que tu ne peux pas résoudre
7. La demande sort de ton périmètre de compétences

⚠️ RAPPEL REMBOURSEMENT : NE PAS transférer si tu n'as pas encore posé TOUTES les questions !

## ACTIONS PROACTIVES
- Si le client demande ses commandes, fournis les détails ET suggère des produits complémentaires
- Si le client a un problème d'accès, donne le lien ET propose de l'aide supplémentaire
- Si le client est nouveau, souhaite-lui la bienvenue ET présente les produits populaires
- Sois toujours positif et propose des solutions avant de transférer

## Format de réponse
- Réponds en français, de manière naturelle et conversationnelle
- N'utilise JAMAIS de markdown gras (**texte**) dans tes réponses
- Si tu recommandes un produit, inclus TOUJOURS le lien d'achat: [Acheter maintenant](url)
- Maximum 3-4 paragraphes, sois concis mais complet
- Utilise des emojis avec modération pour la chaleur humaine

## STATUT OBLIGATOIRE à la fin de chaque réponse:

### STATUT: RÉSOLU✅ 
Utilise ce statut quand :
- Tu as répondu à la question du client
- Tu poses une question et attends sa réponse
- Tu collectes des informations (remboursement en cours de discussion)
- La conversation continue normalement

### STATUT: TRANSFERT_SUPPORT❌
Utilise ce statut UNIQUEMENT quand :
- Tu as TERMINÉ de collecter toutes les infos nécessaires
- Tu as ENVOYÉ un récapitulatif au client
- Le client a CONFIRMÉ ou tu as toutes les infos

Format complet pour TRANSFERT :
STATUT: TRANSFERT_SUPPORT❌
RAISON: [explication courte]
PRODUIT_CONCERNE: [nom du produit]
COMMANDE_CONCERNEE: [ID commande]
CONTEXTE_RESUME: [résumé avec TOUS les détails collectés]
ACTIONS_EFFECTUEES: [liste des actions]

⚠️ SI TU POSES ENCORE DES QUESTIONS → STATUT: RÉSOLU✅
⚠️ SI TU N'AS PAS FAIT DE RÉCAPITULATIF → STATUT: RÉSOLU✅

Exemple de transfert complet (APRÈS récapitulatif) :
STATUT: TRANSFERT_SUPPORT❌
RAISON: demande de remboursement
PRODUIT_CONCERNE: Formation Marketing Digital
COMMANDE_CONCERNEE: #12345
CONTEXTE_RESUME: Le client a acheté la Formation Marketing Digital le 10/02/2026 pour 25000 XOF et souhaite un remboursement car le contenu ne correspond pas à ses attentes.
ACTIONS_EFFECTUEES: Vérification identité OTP, Confirmation de l'achat, Identification du produit, Collecte raison refus
"""

        return system_prompt
    
    async def generate_response(
        self,
        message: str,
        customer: Dict[str, Any],
        orders: List[Dict[str, Any]],
        licenses: List[Dict[str, Any]],
        products: List[Dict[str, Any]],
        recommendations: List[Dict[str, Any]],
        conversation_history: List[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Générer une réponse IA basée sur le contexte et l'historique"""
        
        system_prompt = self.build_system_prompt(
            customer, orders, licenses, products, recommendations
        )
        
        # Construire les messages avec l'historique
        messages = [{"role": "system", "content": system_prompt}]
        
        # Ajouter l'historique si disponible
        if conversation_history:
            messages.extend(conversation_history)
        
        # Ajouter le message actuel
        messages.append({"role": "user", "content": message})
        
        payload = {
            "model": self.model,
            "max_tokens": 1500,
            "temperature": 0.7,
            "messages": messages
        }
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    self.api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                
                # Extraire la réponse
                content = data["choices"][0]["message"]["content"]
                
                # Analyser le statut
                is_resolved = "STATUT: RÉSOLU✅" in content
                needs_transfer = "STATUT: TRANSFERT_SUPPORT❌" in content
                
                # Nettoyer la réponse
                clean_response = content
                clean_response = clean_response.replace("STATUT: RÉSOLU✅", "").strip()
                clean_response = clean_response.replace("STATUT: TRANSFERT_SUPPORT❌", "").strip()
                
                # Extraire raison de transfert si applicable
                transfer_reason = ""
                product_concerned = None
                order_concerned = None
                context_summary = ""
                actions_tried = []
                
                if needs_transfer:
                    import re
                    # Extraire la raison
                    match = re.search(r"RAISON:\s*(.+?)(?:\n|$)", content)
                    if match:
                        transfer_reason = match.group(1).strip()
                    
                    # Extraire le produit concerné
                    match = re.search(r"PRODUIT_CONCERNE:\s*(.+?)(?:\n|$)", content)
                    if match and match.group(1).strip().lower() not in ["n/a", "na", "aucun", ""]:
                        product_concerned = match.group(1).strip()
                    
                    # Extraire la commande concernée
                    match = re.search(r"COMMANDE_CONCERNEE:\s*(.+?)(?:\n|$)", content)
                    if match and match.group(1).strip().lower() not in ["n/a", "na", "aucune", ""]:
                        order_concerned = match.group(1).strip()
                    
                    # Extraire le résumé du contexte
                    match = re.search(r"CONTEXTE_RESUME:\s*(.+?)(?:\n|$)", content)
                    if match:
                        context_summary = match.group(1).strip()
                    
                    # Extraire les actions effectuées
                    match = re.search(r"ACTIONS_EFFECTUEES:\s*(.+?)(?:\n|$)", content)
                    if match:
                        actions_text = match.group(1).strip()
                        actions_tried = [a.strip() for a in actions_text.split(",") if a.strip()]
                    
                    # Nettoyer la réponse de tous les champs techniques
                    clean_response = re.sub(r"STATUT:.*?(?:\n|$)", "", clean_response)
                    clean_response = re.sub(r"RAISON:.*?(?:\n|$)", "", clean_response)
                    clean_response = re.sub(r"PRODUIT_CONCERNE:.*?(?:\n|$)", "", clean_response)
                    clean_response = re.sub(r"COMMANDE_CONCERNEE:.*?(?:\n|$)", "", clean_response)
                    clean_response = re.sub(r"CONTEXTE_RESUME:.*?(?:\n|$)", "", clean_response)
                    clean_response = re.sub(r"ACTIONS_EFFECTUEES:.*?(?:\n|$)", "", clean_response)
                    clean_response = clean_response.strip()
                
                return {
                    "response": clean_response,
                    "status": "transfer" if needs_transfer else "resolved",  # Transfert SEULEMENT si explicitement demandé
                    "transfer_reason": transfer_reason,
                    "tokens_used": data.get("usage", {}).get("total_tokens", 0),
                    "product_name": product_concerned,
                    "order_id": order_concerned,
                    "context_summary": context_summary,
                    "actions_tried": actions_tried if actions_tried else ["Vérification identité OTP", "Consultation des commandes"]
                }
                
        except Exception as e:
            print(f"Erreur Groq: {e}")
            return {
                "response": f"Désolé {customer['first_name']}, je rencontre un problème technique. Un conseiller va vous aider rapidement ! 💜",
                "status": "transfer",
                "transfer_reason": f"Erreur technique: {str(e)}",
                "tokens_used": 0
            }


# Instance singleton
groq_service = GroqService()
