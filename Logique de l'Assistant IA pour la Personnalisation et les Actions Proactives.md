# Logique de l'Assistant IA pour la Personnalisation et les Actions Proactives

Ce document décrit la logique détaillée de l'assistant IA au sein du workflow n8n, en se concentrant sur la personnalisation de l'expérience client et la mise en œuvre d'actions proactives, inspirées par le modèle visuel fourni.

## 1. Flux Général de l'Interaction Client

Le processus d'interaction avec le client suivra les étapes suivantes :

1.  **Réception du Message** : Le webhook n8n reçoit le message initial du client.
2.  **Extraction des Données Initiales** : Les informations telles que l'email, le message, et un éventuel jeton de session/OTP sont extraites.
3.  **Identification du Client et Validation de Session** : Le système tente d'identifier le client et de valider sa session existante (si un jeton est fourni).
4.  **Récupération des Données Client** : Si le client est identifié, ses informations détaillées et son historique d'achat sont récupérés via l'API Chariow.
5.  **Analyse de l'Intention par l'IA** : Le message du client est analysé par l'IA (Groq) en tenant compte du contexte client (historique d'achat, statut de session).
6.  **Détermination de l'Action** : En fonction de l'intention détectée et du statut de sécurité (session valide, OTP requis), l'assistant décide de l'action à entreprendre.
7.  **Exécution de l'Action et Réponse Personnalisée** : L'action est exécutée (envoi d'OTP, fourniture de lien, réponse à une question) et une réponse personnalisée est envoyée au client.

## 2. Reconnaissance Client et Personnalisation

L'objectif est de reproduire l'expérience 
personnalisée vue dans la capture d'écran ("Bonjour Maurice ! Je vois que tu as acheté...").

### 2.1. Identification du Client

*   **Priorité 1 : Jeton de Session Valide** : Si un `session_token` est présent et validé par le `Session & OTP Manager`, l'email du client est extrait du JWT. C'est la méthode la plus rapide et la plus fiable pour identifier un client récurrent.
*   **Priorité 2 : Email dans le Message** : L'IA (Groq) sera entraînée à extraire l'adresse e-mail du client directement à partir de son message initial si elle n'est pas fournie explicitement dans le payload du webhook.
*   **Priorité 3 : Demande d'Email** : Si aucune des méthodes précédentes ne permet d'identifier le client, l'assistant demandera poliment l'adresse e-mail pour continuer.

### 2.2. Récupération des Données Chariow

Une fois l'email du client obtenu, le workflow utilisera les nodes Chariow API :

*   **`GET /v1/customers` (filtré par email si possible) ou `GET /v1/customers/{customerId}`** : Pour récupérer le `first_name` et `last_name` du client afin de personnaliser le salut ("Bonjour Maurice !").
*   **`GET /v1/sales` (filtré par `customerId`)** : Pour obtenir la liste des achats du client. Cette liste sera ensuite traitée pour identifier le produit le plus pertinent en fonction du message du client.

## 3. Analyse de l'Intention et Actions Proactives avec Groq AI

Le node Groq AI jouera un rôle central dans la compréhension du message client et la détermination de la réponse la plus pertinente.

### 3.1. Prompt Engineering pour Groq

Le prompt envoyé à Groq inclura :

*   **Le message original du client.**
*   **Le nom du client** (si identifié).
*   **L'historique d'achat du client** (liste des produits achetés avec leurs dates et liens de téléchargement/accès, si disponibles via l'API Chariow).
*   **Instructions spécifiques** : Demander à l'IA de :
    *   Identifier l'intention du client (ex: problème d'accès, question générale, demande de remboursement).
    *   Identifier le produit spécifique auquel le client fait référence (si applicable).
    *   Suggérer une action proactive (ex: fournir un lien de téléchargement, rediriger vers la FAQ, demander plus d'informations).
    *   Formuler une réponse personnalisée et empathique.
    *   Indiquer si l'action est "sensible" et nécessite une vérification OTP.

**Exemple de Prompt (simplifié) :**

```
Tu es un assistant de support client pour Chariow. Ton rôle est d'aider les clients de manière personnalisée et proactive.

Informations client:
Nom: {{customer_name}}
Historique d'achats: {{customer_purchases_json}}

Message du client: "{{customer_message}}"

Analyse ce message et fournis une réponse structurée en JSON avec les champs suivants:
{
  "intention": "<intention_identifiee>",
  "produit_concerne": "<nom_du_produit_si_identifie>",
  "action_suggeree": "<action_proactive_ex_fournir_lien_telechargement>",
  "reponse_personnalisee": "<reponse_a_envoyer_au_client>",
  "necessite_otp": <true/false>
}
```

### 3.2. Détermination des Actions

Le résultat JSON de Groq sera ensuite utilisé par des nodes `If` ou `Switch` pour diriger le workflow :

*   **Si `necessite_otp` est `true`** : Le workflow déclenchera le processus OTP via le `Session & OTP Manager`.
*   **Si `action_suggeree` est `fournir_lien_telechargement`** : Le workflow extraira le lien de téléchargement du produit concerné (préalablement récupéré via l'API Chariow) et l'inclura dans la `reponse_personnalisee`.
*   **Autres intentions** : Le workflow pourra rediriger vers des FAQ, créer un ticket de support humain, ou fournir des informations générales.

## 4. Gestion des Réponses Personnalisées

Les réponses finales au client seront construites en utilisant la `reponse_personnalisee` générée par Groq, potentiellement enrichie par des éléments dynamiques du workflow (ex: code OTP, lien de téléchargement).

*   **Format Rich Text** : Si la plateforme de support le permet, les réponses pourront inclure des éléments de formatage (gras, liens cliquables) pour une meilleure lisibilité, comme le lien de téléchargement dans la capture d'écran.
*   **Messages d'Erreur et de Statut** : Des messages clairs seront envoyés pour informer le client de l'état de sa demande (OTP envoyé, OTP invalide, session validée, etc.).

## 5. Intégration de la Sécurité OTP

Le `Session & OTP Manager` (tel que défini dans le document d'architecture technique) sera intégré à ce flux. Avant toute action sensible identifiée par l'IA, le système vérifiera la validité de la session ou demandera un OTP.

*   **Déclenchement OTP** : Si l'IA indique `necessite_otp: true` et qu'aucune session valide n'existe, le workflow enverra un OTP.
*   **Validation OTP** : Le client fournira l'OTP, qui sera validé par le `Session & OTP Manager`. Une fois validé, une session sera créée, permettant au client de poursuivre sans nouvelle vérification pendant une durée définie.

## Références

[^1]: [Installation n8n - Chariow Developers](https://chariow.dev/fr/n8n/setup)
[^2]: [API Introduction - Chariow Developers](https://chariow.dev/api-reference/introduction)
[^3]: [Get Customer - Chariow Developers](https://chariow.dev/api-reference/customers/get-customer)
[^4]: [List Sales - Chariow Developers](https://chariow.dev/api-reference/sales/list-sales)
