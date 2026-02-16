# Architecture Technique et Schéma de Données pour l'Assistant Support Chariow

Ce document détaille l'architecture technique et le schéma de données nécessaires pour implémenter un assistant support Chariow avancé, capable de reconnaissance client personnalisée, de gestion de l'historique d'achat et de support proactif sécurisé par OTP, en s'appuyant sur les capacités de n8n et l'API Chariow.

## 1. Architecture Générale du Workflow n8n

Le workflow n8n sera structuré autour des principes suivants :

*   **Point d'entrée unique** : Un Webhook recevra toutes les requêtes du client.
*   **Pré-traitement des données** : Extraction des informations clés (email, message, session_token, otp_code).
*   **Gestion centralisée de l'authentification et de la session** : Un module dédié (node `Code` ou série de nodes) gérera l'OTP et les sessions, en interagissant avec une base de données externe pour la persistance.
*   **Récupération des données client** : Utilisation des nodes Chariow pour obtenir les informations client et l'historique d'achat.
*   **Logique métier et IA** : Traitement du message client par l'IA (Groq) pour comprendre l'intention et déclencher les actions appropriées.
*   **Actions proactives et personnalisées** : Réponse dynamique basée sur les données client et l'analyse de l'IA.
*   **Gestion des réponses** : Envoi de messages personnalisés au client.

## 2. Schéma de Données pour la Persistance (OTP, Sessions, Clients)

Pour garantir la persistance et la scalabilité, une base de données externe (par exemple, PostgreSQL ou MySQL) est recommandée. Voici les schémas de tables proposés :

### 2.1. Table `otp_codes`

Cette table stockera les codes OTP générés et leurs métadonnées. Elle est cruciale pour la validation et la gestion des tentatives.

| Champ           | Type de Données | Description                                                               | Contraintes                 |
| :-------------- | :-------------- | :------------------------------------------------------------------------ | :-------------------------- |
| `id`            | UUID/INT        | Identifiant unique de l'enregistrement OTP                                | Clé primaire, auto-incrément |
| `email`         | VARCHAR(255)    | Adresse e-mail du client associé à l'OTP                                 | Non nul, Index unique       |
| `code`          | VARCHAR(6)      | Code OTP généré                                                           | Non nul                     |
| `expires_at`    | TIMESTAMP       | Date et heure d'expiration du code OTP                                    | Non nul                     |
| `attempts`      | INT             | Nombre de tentatives de validation échouées pour cet OTP                  | Par défaut 0, Non nul       |
| `created_at`    | TIMESTAMP       | Date et heure de création de l'enregistrement                             | Par défaut CURRENT_TIMESTAMP |
| `updated_at`    | TIMESTAMP       | Date et heure de la dernière mise à jour de l'enregistrement              | Par défaut CURRENT_TIMESTAMP |

### 2.2. Table `sessions`

Cette table gérera les sessions actives des clients, permettant de les reconnaître sans redemander un OTP à chaque interaction.

| Champ           | Type de Données | Description                                                               | Contraintes                 |
| :-------------- | :-------------- | :------------------------------------------------------------------------ | :-------------------------- |
| `id`            | UUID/INT        | Identifiant unique de la session                                          | Clé primaire, auto-incrément |
| `session_token` | VARCHAR(255)    | Jeton de session (JWT recommandé)                                         | Non nul, Index unique       |
| `email`         | VARCHAR(255)    | Adresse e-mail du client associé à la session                             | Non nul, Index              |
| `expires_at`    | TIMESTAMP       | Date et heure d'expiration de la session                                  | Non nul                     |
| `created_at`    | TIMESTAMP       | Date et heure de création de la session                                   | Par défaut CURRENT_TIMESTAMP |
| `updated_at`    | TIMESTAMP       | Date et heure de la dernière mise à jour de la session                    | Par défaut CURRENT_TIMESTAMP |

### 2.3. Accès aux Données Clients Chariow

Les données clients principales (nom, email, historique d'achat) seront récupérées directement via l'API Chariow. Il n'est pas recommandé de dupliquer ces données dans votre base de données locale, sauf pour des besoins spécifiques de cache ou d'agrégation. Le workflow utilisera les nodes Chariow API pour :

*   `GET /v1/customers/{customerId}` : Pour obtenir les détails d'un client spécifique en utilisant son `email` pour le retrouver via l'API Chariow (nécessitera peut-être une recherche préalable par email si l'API ne supporte pas directement la recherche par email sur cet endpoint, ou l'utilisation de `GET /v1/customers` avec un filtre si disponible).
*   `GET /v1/sales` ou `GET /v1/customers/{customerId}/sales` : Pour récupérer l'historique des achats du client. L'API Chariow propose un endpoint `GET List Sales` [^4] qui pourrait être filtré par client.

## 3. Implémentation des Composants Clés dans n8n

### 3.1. Gestionnaire OTP et Session (Node `Code` amélioré)

Le node `Session & OTP Manager` actuel sera considérablement amélioré :

*   **Connexion à la Base de Données** : Utilisation de nodes de base de données (par exemple, `Postgres` ou `MySQL`) pour interagir avec les tables `otp_codes` et `sessions`.
    *   **Génération OTP** : Insérer un nouvel enregistrement dans `otp_codes`.
    *   **Validation OTP** : Lire et mettre à jour `attempts` dans `otp_codes`, puis supprimer l'enregistrement si validé ou expiré.
    *   **Création/Validation Session** : Insérer/lire/mettre à jour les enregistrements dans `sessions`.
*   **Implémentation JWT** : Le node `Code` utilisera une bibliothèque Node.js pour générer et vérifier les JWT. La clé secrète JWT sera stockée dans les **Credentials n8n** comme une variable sécurisée.

### 3.2. Intégration Chariow API

*   **Node Chariow** : Le node Chariow officiel sera utilisé pour toutes les interactions avec l'API Chariow. Cela simplifie l'authentification et la gestion des requêtes.
    *   **Recherche Client** : Utiliser le node Chariow pour rechercher un client par email ou ID.
    *   **Historique d'Achat** : Récupérer les ventes associées au client pour identifier les produits achetés.

### 3.3. Logique de Personnalisation et d'Actions Proactives

*   **Reconnaissance Client** : Dès la réception du message, le workflow tentera d'identifier le client via son email (si fourni) ou un `session_token` valide.
*   **Récupération Proactive** : Une fois le client identifié, le workflow récupérera automatiquement son nom et son historique d'achat via l'API Chariow.
*   **Analyse de l'Intention (Groq AI)** : Le node Groq AI analysera le message du client et les données contextuelles (historique d'achat) pour déterminer l'intention. Par exemple, si le client mentionne un problème d'accès, l'IA pourra identifier le produit concerné et suggérer le lien de téléchargement approprié.
*   **Réponses Dynamiques** : Les messages de réponse seront construits dynamiquement en utilisant les informations personnalisées (nom du client, produit acheté, lien de téléchargement).

## 4. Sécurité Renforcée

*   **Clés API et Secrets** : Toutes les clés API (Chariow, JWT Secret, Base de données) seront stockées dans les **Credentials n8n** ou des variables d'environnement, jamais en clair dans le code du workflow.
*   **Expiration des OTP et Sessions** : Les mécanismes d'expiration seront appliqués au niveau de la base de données et de la logique du workflow.
*   **Rate Limiting** : Maintenir et potentiellement renforcer le rate limiting pour l'envoi d'OTP.
*   **Journalisation** : Mettre en place une journalisation adéquate pour suivre les événements de sécurité et les erreurs.

## Références

[^1]: [Installation n8n - Chariow Developers](https://chariow.dev/fr/n8n/setup)
[^2]: [API Introduction - Chariow Developers](https://chariow.dev/api-reference/introduction)
[^3]: [Get Customer - Chariow Developers](https://chariow.dev/api-reference/customers/get-customer)
[^4]: [List Sales - Chariow Developers](https://chariow.dev/api-reference/sales/list-sales)
