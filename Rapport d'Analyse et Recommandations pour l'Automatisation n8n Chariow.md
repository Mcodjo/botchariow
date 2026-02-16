# Rapport d'Analyse et Recommandations pour l'Automatisation n8n Chariow

## Introduction

Ce rapport présente une analyse approfondie de la documentation n8n de Chariow et du workflow n8n fourni, dans le but de proposer des recommandations pour la mise en place d'une automatisation sécurisée de manipulation des données clients avec un système d'authentification à usage unique (OTP).

## 1. Analyse de la Documentation Chariow n8n

La documentation de Chariow Developers [^1] fournit des instructions claires pour l'installation et la configuration du node communautaire Chariow sur une instance n8n auto-hébergée. Elle détaille les prérequis (instance n8n v1.0+, clé API Chariow, Node.js >= 18.10) et les méthodes d'installation via `npm` ou Docker. La configuration des identifiants API est également expliquée, soulignant l'utilisation d'une clé API `sk_` pour l'authentification.

### 1.1. Intégration n8n

Le node Chariow pour n8n permet d'interagir avec la boutique Chariow. Deux types de nodes sont disponibles :

*   **Chariow** : Pour effectuer des actions telles que l'obtention, la liste ou la création de ressources.
*   **Chariow Trigger** : Pour démarrer des workflows en réponse à des événements spécifiques de la boutique.

### 1.2. Référence API Chariow

La référence API [^2] décrit une API RESTful permettant d'interagir programmatiquement avec une boutique Chariow. Les points clés sont :

*   **URL de base** : `https://api.chariow.com/v1`
*   **Authentification** : Utilise l'authentification par jeton Bearer avec la clé API Chariow (`Authorization: Bearer sk_live_your_api_key`).
*   **Format des requêtes/réponses** : JSON est le format standard. Les requêtes POST/PUT nécessitent l'en-tête `Content-Type: application/json`.
*   **Pagination** : Les endpoints de liste utilisent une pagination basée sur un curseur.
*   **Endpoints disponibles** : L'API offre des endpoints pour gérer les produits, les ventes, les clients, les licences, les réductions, etc.

Pour la manipulation des données clients, les endpoints suivants sont pertinents :

*   `GET /v1/customers` : Lister les clients.
*   `GET /v1/customers/{customerId}` : Obtenir les détails d'un client spécifique [^3]. La réponse inclut des informations détaillées comme `id`, `name`, `first_name`, `last_name`, `email`, `avatar_url`, `phone`, `store`, `created_at`, et `updated_at`.

## 2. Analyse du Workflow n8n Actuel (SupportBotpourvendeursChariow(avecOTP)(1).json)

Le workflow n8n fourni est conçu pour un bot de support client intégrant un système OTP pour les actions sensibles. Voici une décomposition de ses composants clés :

*   **Webhook - Receive Support Message** : Point d'entrée du workflow, recevant les messages de support via une méthode POST sur le chemin `support-chat`.
*   **Extract Customer Data** : Un node `Set` qui extrait les données du client (`customer_email`, `customer_message`, `conversation_id`, `session_token`, `otp_code`) du corps de la requête webhook.
*   **Session & OTP Manager** : C'est un node `Code` central qui gère la logique de session et d'OTP. Il effectue les actions suivantes :
    *   Définit une configuration OTP (longueur du code, expiration, durée de session, tentatives max, intervalle de renvoi, clé secrète).
    *   Utilise `staticData` pour stocker les OTP en attente, les sessions actives et les limites de débit. **Ceci est une implémentation in-memory et non persistante.**
    *   Génère des codes OTP et des jetons de session (actuellement encodés en Base64, avec une note pour utiliser JWT en production).
    *   Valide les sessions existantes et les codes OTP fournis.
    *   Détecte les actions sensibles dans le message du client via une liste de mots-clés.
    *   Gère le rate limiting pour l'envoi d'OTP.
    *   Détermine l'action à suivre (`continue`, `send_otp`, `validate_otp`, `otp_invalid`, `rate_limited`, `session_valid`).
*   **Conditional Nodes (If)** : Plusieurs nodes `If` (`Action = Continue?`, `Action = Send OTP?`, `Action = OTP Invalid?`, `Action = Rate Limited?`) dirigent le flux du workflow en fonction du résultat du `Session & OTP Manager`.
*   **Email Sending** : Des nodes `Send Email` sont utilisés pour envoyer les codes OTP aux clients ou des messages d'erreur.
*   **Customer Data Retrieval** : Des nodes comme `Get Customer Data` et `Get Shop Products` (probablement des nodes Chariow API) sont utilisés pour récupérer les informations pertinentes après une session validée.
*   **AI Analysis (Groq)** : Le workflow intègre une analyse par IA (Groq) pour traiter les messages des clients et prendre des décisions (`Decision - Resolved or Transfer?`).
*   **Response Nodes** : Des nodes `Response` envoient des retours au client en fonction de l'état du workflow (OTP envoyé, OTP invalide, etc.).

### 2.1. Points Forts de l'Implémentation Actuelle

*   **Sécurité par OTP** : L'intégration d'un système OTP pour les actions sensibles est une excellente pratique de sécurité.
*   **Gestion de Session** : Le workflow tente de gérer les sessions pour éviter de demander un OTP à chaque interaction.
*   **Modularité** : Le workflow est bien structuré avec des nodes dédiés à des tâches spécifiques (extraction de données, gestion OTP, envoi d'e-mails, appels API, IA).
*   **Détection d'Actions Sensibles** : L'approche par mots-clés, bien que perfectible, est un bon début pour identifier les requêtes nécessitant une authentification supplémentaire.

### 2.2. Faiblesses et Axes d'Amélioration

*   **Persistance des Données OTP/Session** : L'utilisation de `staticData` dans le node `Code` pour stocker les OTP et les sessions est le point le plus critique. Ces données sont **volatiles** et seront perdues si l'instance n8n redémarre, si le workflow est désactivé/réactivé, ou si plusieurs workers n8n sont utilisés. Cela rend le système non fiable et non scalable en production.
*   **Sécurité du Jeton de Session** : Le commentaire dans le code indique que le jeton de session est un simple encodage Base64 et qu'un JWT devrait être utilisé en production. C'est une vulnérabilité potentielle si le contenu du jeton est sensible ou s'il doit être vérifié cryptographiquement.
*   **Clé Secrète OTP** : La `SECRET_KEY` est hardcodée dans le node `Code`. Elle devrait être externalisée dans une variable d'environnement n8n ou un identifiant sécurisé.
*   **Robustesse de la Détection d'Actions Sensibles** : La détection par mots-clés peut être contournée ou générer des faux positifs/négatifs. Une approche plus sophistiquée (par exemple, basée sur l'intention de l'IA ou une liste d'actions explicites) pourrait être envisagée.
*   **Gestion des Erreurs API** : Le workflow ne montre pas de gestion explicite des erreurs pour les appels à l'API Chariow (par exemple, si un client n'est pas trouvé).

## 3. Recommandations

Pour améliorer la robustesse, la sécurité et la scalabilité de cette automatisation, les recommandations suivantes sont proposées :

### 3.1. Amélioration de la Persistance et de la Sécurité des Données OTP/Session

La priorité absolue est de remplacer l'utilisation de `staticData` par un mécanisme de stockage persistant et sécurisé :

*   **Base de Données Externe (Recommandé)** : Intégrer une base de données (par exemple, PostgreSQL, MySQL, Redis pour le cache et les sessions) pour stocker les OTP et les informations de session. n8n peut se connecter à ces bases de données via des nodes dédiés (par exemple, `Postgres`, `MySQL`, `Redis`). Cela garantira la persistance des données même en cas de redémarrage de n8n ou d'utilisation de plusieurs instances.
    *   **OTP Store** : Une table `otp_codes` pourrait stocker `email`, `code`, `expires_at`, `attempts`. Chaque fois qu'un OTP est généré ou vérifié, le workflow interagirait avec cette table.
    *   **Session Store** : Une table `sessions` pourrait stocker `session_token`, `email`, `expires_at`. Le `Session & OTP Manager` vérifierait et mettrait à jour cette table.
*   **Utilisation de JWT pour les Sessions** : Implémenter de véritables JSON Web Tokens (JWT) pour les jetons de session. Cela implique :
    *   Générer des JWT signés avec une clé secrète (stockée en toute sécurité dans n8n).
    *   Vérifier la signature et l'expiration du JWT à chaque requête.
    *   n8n peut utiliser des nodes `Code` avec des bibliothèques Node.js (via `npm install`) pour gérer les JWT, ou des services externes si disponibles.
*   **Externalisation de la Clé Secrète** : La `SECRET_KEY` pour l'OTP (et pour la signature JWT) doit être stockée en tant que **Credential n8n** de type `Generic Credential` ou `Environment Variable`. Cela empêche qu'elle soit exposée dans le code du workflow et permet une gestion centralisée et sécurisée.

### 3.2. Optimisation de la Manipulation des Données Clients Chariow

*   **Utilisation des Nodes Chariow API** : Pour récupérer les données clients, utilisez les nodes Chariow dédiés (`Chariow` node avec l'opération `Get Customer` ou `List Customers`) plutôt que de potentiellement recréer des appels HTTP manuels. Ces nodes gèrent l'authentification et le formatage des requêtes/réponses automatiquement.
*   **Gestion des Erreurs API** : Ajoutez des branches de gestion d'erreurs après les appels à l'API Chariow. Par exemple, si `Get Customer` renvoie un 404 (client non trouvé), le workflow devrait pouvoir gérer cette situation gracieusement (par exemple, informer le client que son email n'est pas associé à un compte).
*   **Mise à Jour des Données Clients** : Si l'objectif est de manipuler (modifier) les données clients, vérifiez si l'API Chariow propose des endpoints `PUT` ou `POST` pour la mise à jour des profils clients. Si ce n'est pas le cas, cette fonctionnalité ne pourra pas être implémentée via l'API.

### 3.3. Amélioration de l'Expérience Utilisateur et de la Robustesse

*   **Détection d'Actions Sensibles** : Pour une meilleure robustesse, envisagez de :
    *   **Définir des actions explicites** : Plutôt que de se fier uniquement aux mots-clés, le bot pourrait demander explicitement à l'utilisateur s'il souhaite effectuer une action sensible (par exemple, "Voulez-vous accéder à vos informations de commande ?").
    *   **Intégration IA plus poussée** : Utiliser le node Groq AI pour une analyse d'intention plus sophistiquée, capable de classer les requêtes comme "sensibles" ou "non sensibles" avec une plus grande précision.
*   **Messages Utilisateur Clairs** : Assurez-vous que tous les messages envoyés au client (OTP envoyé, OTP invalide, tentatives restantes, rate limiting) sont clairs, concis et utiles.

## Conclusion

L'automatisation n8n actuelle pose une base solide pour un bot de support client avec OTP. Cependant, des améliorations significatives sont nécessaires en matière de persistance des données, de sécurité des jetons de session et de gestion des clés secrètes pour garantir un système fiable et sécurisé en production. La migration vers une base de données externe pour le stockage des OTP et des sessions, combinée à l'utilisation de JWT et à l'externalisation des clés secrètes, transformera ce workflow en une solution robuste et prête pour la production.

## Références

[^1]: [Installation n8n - Chariow Developers](https://chariow.dev/fr/n8n/setup)
[^2]: [API Introduction - Chariow Developers](https://chariow.dev/api-reference/introduction)
[^3]: [Get Customer - Chariow Developers](https://chariow.dev/api-reference/customers/get-customer)
