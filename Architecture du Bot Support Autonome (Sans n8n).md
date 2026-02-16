# Architecture du Bot Support Autonome (Sans n8n)

Pour remplacer n8n, nous allons construire une application web légère utilisant **Python** avec le framework **FastAPI**. Cette approche offre une grande flexibilité et des performances optimales.

## 1. Stack Technique
*   **Langage**: Python 3.11
*   **Framework Web**: FastAPI (pour gérer les webhooks et les requêtes API)
*   **Client API**: `httpx` ou `requests` pour communiquer avec Chariow et Groq.
*   **Authentification**: `pyotp` pour la génération et la vérification des codes OTP.
*   **IA**: Bibliothèque `groq` officielle.
*   **Gestion d'environnement**: `python-dotenv` pour sécuriser les clés API.

## 2. Structure du Code
L'application sera organisée autour de trois modules principaux :
1.  **Chariow Manager**: Gère l'authentification et la récupération des données (clients, ventes, licences).
2.  **Groq Engine**: Gère les prompts et les appels à l'IA pour générer les réponses.
3.  **OTP Service**: Gère la logique de création de secret TOTP et la validation.

## 3. Flux de l'Application
1.  **Réception**: Le bot reçoit une requête via un endpoint `/support`.
2.  **Analyse**: Il identifie le client et vérifie si la demande est sensible.
3.  **Contexte**: Il interroge Chariow pour obtenir l'historique d'achat.
4.  **OTP (Optionnel)**: Si sensible, il génère un code et attend la validation.
5.  **Génération**: Il envoie tout le contexte à Groq.
6.  **Réponse**: Il renvoie la réponse formatée.
