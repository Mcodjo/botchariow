# 📦 Chariow Support Bot - Workflow n8n

## 🎯 Ce que contient ce package

- **chariow-support-bot-workflow.json** : Le workflow complet prêt à importer
- **README.md** : Ce fichier d'instructions (vous êtes ici)

---

## 🚀 INSTALLATION RAPIDE

### Étape 1️⃣ : Importer le workflow dans n8n

1. **Connectez-vous à votre compte n8n.cloud**
   - Allez sur https://app.n8n.cloud
   - Connectez-vous avec vos identifiants

2. **Importez le workflow**
   - Cliquez sur **"Workflows"** dans le menu de gauche
   - Cliquez sur le bouton **"Add Workflow"** en haut à droite
   - Sélectionnez **"Import from File"**
   - Choisissez le fichier **chariow-support-bot-workflow.json**
   - Cliquez sur **"Import"**

3. **Le workflow est maintenant importé !**
   - Vous verrez tous les nodes connectés automatiquement
   - 12 nodes au total formant le flux complet

---

## ⚙️ CONFIGURATION OBLIGATOIRE

### ❗ AVANT D'ACTIVER LE WORKFLOW, VOUS DEVEZ CONFIGURER 3 CREDENTIALS

---

### 🔑 Credential 1 : Chariow MCP API

**Node concerné :** "Get Customer Data from Chariow"

#### Option A : Via node Chariow (si installé)
1. Installez le node communautaire `n8n-nodes-chariow`
2. Créez un credential OAuth2 pour Chariow
3. Client ID et Secret à obtenir depuis https://app.chariow.com → Paramètres → Développeurs → Applications OAuth

#### Option B : Via HTTP Request (recommandé)
Le workflow utilise déjà cette méthode. Voici comment configurer :

1. **Obtenez vos credentials OAuth Chariow :**
   - Allez sur https://app.chariow.com
   - **Paramètres** → **Développeurs** → **Applications OAuth**
   - Créez une nouvelle application :
     ```
     Nom : n8n Support Bot
     Callback URL : https://votre-instance.app.n8n.cloud/rest/oauth2-credential/callback
     ```
   - Copiez le **Client ID** et **Client Secret**

2. **Dans n8n, configurez le credential :**
   - Ouvrez le node "Get Customer Data from Chariow"
   - Cliquez sur le credential (ou Create New)
   - Type : **Header Auth** ou **OAuth2** selon disponibilité
   - Pour l'instant, créez un credential vide, nous allons le configurer

3. **Configuration OAuth2 (méthode recommandée) :**
   ```
   Grant Type : Authorization Code
   Authorization URL : https://app.chariow.com/oauth/authorize
   Access Token URL : https://app.chariow.com/oauth/token
   Client ID : [Votre Client ID]
   Client Secret : [Votre Client Secret]
   Scope : read write
   Authentication : Header
   ```

---

### 🔑 Credential 2 : Claude API (Anthropic)

**Node concerné :** "Claude AI Analysis"

1. **Obtenez votre clé API Claude :**
   - Allez sur https://console.anthropic.com
   - Créez un compte ou connectez-vous
   - **API Keys** → **Create Key**
   - Donnez un nom : "n8n Support Bot"
   - **COPIEZ LA CLÉ** (commence par `sk-ant-...`)
   - ⚠️ Elle ne sera affichée qu'une fois !

2. **Dans n8n, configurez le credential :**
   - Ouvrez le node "Claude AI Analysis"
   - Credential type : **Header Auth**
   - Configuration :
     ```
     Name : x-api-key
     Value : [Collez votre clé API qui commence par sk-ant-...]
     ```

3. **Sauvegardez le credential**

---

### 🔑 Credential 3 : Google Sheets (Pour tickets)

**Node concerné :** "Create Support Ticket (Google Sheets)"

1. **Créez une Google Sheet pour les tickets :**
   - Allez sur https://sheets.google.com
   - Créez un nouveau fichier nommé "Support Tickets Chariow"
   - Ajoutez ces colonnes en **ligne 1** (première ligne) :
     ```
     Date | Heure | Email Client | Message | Raison | Statut | Notes
     ```
   - **Copiez l'ID** de la feuille (dans l'URL entre `/d/` et `/edit`)
     - Exemple d'URL : https://docs.google.com/spreadsheets/d/ABC123XYZ/edit
     - L'ID est : ABC123XYZ

2. **Dans n8n, configurez le credential :**
   - Ouvrez le node "Create Support Ticket (Google Sheets)"
   - Cliquez sur "Select Credential" → "Create New"
   - Type : **Google Sheets OAuth2 API**
   - Cliquez sur **"Connect my account"**
   - Autorisez l'accès à Google Sheets

3. **Configurez le Document ID :**
   - Dans le node, section "Document"
   - Mode : **By URL**
   - Collez l'URL complète ou l'ID de votre Google Sheet

---

### 🔑 Credential 4 : Telegram (OPTIONNEL - Pour notifications)

**Node concerné :** "Notify Support via Telegram"

1. **Créez un bot Telegram :**
   - Sur Telegram, cherchez **@BotFather**
   - Envoyez `/newbot`
   - Nom : "Chariow Support Bot"
   - Username : `votrenom_support_bot`
   - **Copiez le TOKEN** (ex: 123456789:ABCdef...)

2. **Obtenez votre Chat ID :**
   - Cherchez **@userinfobot** sur Telegram
   - Envoyez `/start`
   - **Copiez votre ID** (ex: 123456789)

3. **Dans n8n, configurez le credential :**
   - Ouvrez le node "Notify Support via Telegram"
   - Credential type : **Telegram API**
   - Access Token : [Votre bot TOKEN]

4. **Configurez le Chat ID :**
   - Dans le node "Notify Support via Telegram"
   - Champ "Chat ID" : [Votre Chat ID]

---

## ✏️ PERSONNALISATION OBLIGATOIRE

### 🔧 Modifiez ces valeurs dans le workflow

#### 1. Node "Send Transfer Response"
Ouvrez ce node et modifiez le JSON de réponse :

```json
{
  "support_contact": {
    "whatsapp": "+22912345678",        ⬅️ VOTRE NUMÉRO WHATSAPP
    "email": "support@votresite.com",  ⬅️ VOTRE EMAIL SUPPORT
    "phone": "+229 XX XX XX XX"        ⬅️ VOTRE NUMÉRO TEL
  }
}
```

#### 2. Node "Create Support Ticket (Google Sheets)"
Vérifiez que l'ID de votre Google Sheet est correct :
- Remplacez `VOTRE_GOOGLE_SHEET_ID` par l'ID réel

#### 3. Node "Notify Support via Telegram"
Si vous utilisez Telegram :
- Remplacez `VOTRE_TELEGRAM_CHAT_ID` par votre Chat ID réel

---

## ✅ ACTIVATION DU WORKFLOW

Une fois tous les credentials configurés :

1. **Sauvegardez le workflow**
   - Cliquez sur **"Save"** en haut à droite
   - Nom suggéré : "Chariow Support Bot - Production"

2. **Activez le workflow**
   - Toggle le switch **"Inactive"** → **"Active"** en haut à droite
   - Le workflow doit passer en vert

3. **Copiez l'URL du webhook**
   - Ouvrez le premier node "Webhook - Receive Support Message"
   - Cliquez sur **"Copy Production Webhook URL"**
   - Format : `https://votre-instance.app.n8n.cloud/webhook/support-chat`
   - **SAUVEGARDEZ CETTE URL** - vous en aurez besoin pour le chatbot

---

## 🧪 TESTS

### Test 1 : Webhook fonctionne ?

Utilisez cURL ou Postman :

```bash
curl -X POST https://VOTRE-INSTANCE.app.n8n.cloud/webhook/support-chat \
  -H "Content-Type: application/json" \
  -d '{
    "email": "client@example.com",
    "message": "Bonjour, j ai besoin d aide"
  }'
```

**Résultat attendu :**
- Code 200
- Réponse JSON avec status "success"

### Test 2 : Problème résolvable

Avec un **vrai email client** qui existe dans votre Chariow :

```bash
curl -X POST https://VOTRE-INSTANCE.app.n8n.cloud/webhook/support-chat \
  -H "Content-Type: application/json" \
  -d '{
    "email": "vrai-client@example.com",
    "message": "Je n arrive pas à accéder à ma formation"
  }'
```

**Résultat attendu :**
- Réponse avec `"type": "resolved"`
- Message contenant le lien d'accès
- PAS de ticket créé
- PAS de notification

### Test 3 : Problème nécessitant transfert

```bash
curl -X POST https://VOTRE-INSTANCE.app.n8n.cloud/webhook/support-chat \
  -H "Content-Type: application/json" \
  -d '{
    "email": "vrai-client@example.com",
    "message": "Je veux un remboursement"
  }'
```

**Résultat attendu :**
- Réponse avec `"type": "transfer"`
- Ticket créé dans Google Sheets
- Notification Telegram reçue (si configuré)

---

## 🐛 DÉPANNAGE

### Problème : "Execution failed"

**Solution :**
1. Cliquez sur **"Executions"** dans le menu gauche
2. Trouvez l'exécution qui a échoué
3. Cliquez dessus pour voir les détails
4. Identifiez le node en erreur (rouge)
5. Vérifiez le credential de ce node

### Problème : "Authentication failed" sur Chariow

**Solution :**
1. Allez sur le node "Get Customer Data from Chariow"
2. Cliquez sur le credential
3. Bouton "Reconnect Account"
4. Autorisez à nouveau l'accès

### Problème : "Invalid API key" sur Claude

**Solution :**
1. Vérifiez que votre clé commence par `sk-ant-`
2. Créez une nouvelle clé sur https://console.anthropic.com
3. Mettez à jour le credential dans n8n

### Problème : "No data returned" de Chariow

**Solution :**
1. Vérifiez que l'email client existe vraiment dans Chariow
2. Vérifiez l'orthographe de l'email
3. Testez avec un client qui a fait au moins 1 achat

### Problème : Notifications ne sont pas reçues

**Solution :**
1. **Telegram :** Vérifiez le Chat ID et le Bot Token
2. **Google Sheets :** Vérifiez l'ID de la feuille et le credential
3. Testez chaque node individuellement avec "Test step"

---

## 📊 STRUCTURE DU WORKFLOW

```
1. Webhook Trigger
   ↓
2. Extract Customer Data (Variables)
   ↓
3. Get Customer Data from Chariow (API Call)
   ↓
4. Format Data for Claude (JavaScript)
   ↓
5. Claude AI Analysis (API Call)
   ↓
6. Extract and Parse Claude Response (JavaScript)
   ↓
7. Decision - Resolved or Transfer? (IF Node)
   ├─ TRUE (Résolu)
   │  └─ 8a. Send Success Response
   │
   └─ FALSE (Transfert)
      ├─ 8b. Create Support Ticket (Google Sheets)
      ├─ 9. Notify Support via Telegram
      └─ 10. Send Transfer Response
```

---

## 🔐 SÉCURITÉ

### Bonnes pratiques :

1. **Ne partagez JAMAIS :**
   - Vos clés API Claude
   - Vos credentials OAuth Chariow
   - L'URL de votre webhook (gardez-la privée)

2. **Utilisez des environnements séparés :**
   - Un workflow de TEST (inactif)
   - Un workflow de PRODUCTION (actif)

3. **Limitez les accès :**
   - Seules les personnes de confiance doivent avoir accès à n8n
   - Utilisez l'authentification à deux facteurs (2FA)

4. **Surveillez les logs :**
   - Consultez régulièrement les "Executions"
   - Identifiez les comportements suspects

---

## 📈 MÉTRIQUES À SUIVRE

Une fois le bot en production, suivez ces KPIs :

- **Temps de réponse moyen** : < 5 secondes
- **Taux de résolution automatique** : 70-80%
- **Volume de conversations/jour**
- **Top 5 des problèmes rencontrés**
- **Taux d'erreur** : < 5%

Vous pouvez ajouter un node Google Analytics ou un Dashboard pour visualiser ces métriques.

---

## 🎓 PROCHAINES ÉTAPES

Une fois le workflow fonctionnel :

1. **Intégrez le chatbot sur votre site** (code fourni séparément)
2. **Optimisez les prompts Claude** selon vos besoins spécifiques
3. **Ajoutez des automatisations** (envoi factures, relances, etc.)
4. **Créez un dashboard analytics** pour suivre les performances
5. **Formez votre équipe** à interpréter les tickets transférés

---

## 📞 SUPPORT

**Problème avec le workflow ?**
- Consultez les logs dans n8n (Executions)
- Vérifiez la documentation officielle :
  - n8n : https://docs.n8n.io
  - Chariow : https://chariow.dev/fr/mcp/overview
  - Claude : https://docs.anthropic.com

**Communautés :**
- n8n Community : https://community.n8n.io
- Chariow Hub : https://hub.chariow.com

---

## ✅ CHECKLIST FINALE

Avant de déclarer le projet terminé :

- [ ] Workflow importé dans n8n
- [ ] Les 3 credentials configurés (Chariow, Claude, Google Sheets)
- [ ] Credential Telegram configuré (si utilisé)
- [ ] Numéros de téléphone et email modifiés dans "Send Transfer Response"
- [ ] Google Sheet créée avec les bonnes colonnes
- [ ] Workflow sauvegardé
- [ ] Workflow activé (toggle vert)
- [ ] URL webhook copiée et sauvegardée
- [ ] Test 1 réussi (webhook fonctionne)
- [ ] Test 2 réussi (résolution automatique)
- [ ] Test 3 réussi (transfert + notification)
- [ ] Équipe support informée du nouveau système
- [ ] Documentation partagée avec l'équipe

---

## 🎉 FÉLICITATIONS !

Votre bot support client Chariow est maintenant opérationnel !

**Performance attendue :**
- ⚡ Temps de réponse : < 5 secondes
- 🤖 Résolution automatique : 70-80%
- 🌐 Disponibilité : 24/7
- 💰 Coût mensuel : < 30€ (selon volume)

**Bénéfices :**
- Satisfaction client améliorée
- Temps support réduit de 70%
- Réponses instantanées 24/7
- Équipe concentrée sur les cas complexes

Bon support automatisé ! 🚀
