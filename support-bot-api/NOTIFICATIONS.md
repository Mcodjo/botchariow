# 📬 Configuration des Notifications de Transfert

Quand le bot ne peut pas résoudre une demande, il transfert vers un conseiller humain et envoie des notifications.

## 🎯 Canaux de notification disponibles

### 1. **Email** (Recommandé)
L'équipe support reçoit un email détaillé avec :
- Informations client (nom, email, historique)
- Raison du transfert
- Message du client
- Bouton pour contacter directement

**Configuration dans `.env` :**
```env
SUPPORT_EMAIL=votre-email-support@domaine.com
```

L'email utilise déjà la config SMTP existante (Gmail).

---

### 2. **Webhook** (Slack, Discord, ou custom)

#### **Option A : Slack**

1. Créer un Incoming Webhook :
   - Aller sur https://api.slack.com/apps
   - Créer une app → Incoming Webhooks
   - Activer et créer un webhook

2. Ajouter l'URL dans `.env` :
```env
SUPPORT_WEBHOOK_URL=https://hooks.slack.com/services/XXX/YYY/ZZZ
```

Le bot détecte automatiquement Slack et envoie des messages formatés avec blocks.

---

#### **Option B : Discord**

1. Créer un webhook Discord :
   - Paramètres du salon → Intégrations → Webhooks
   - Créer un webhook et copier l'URL

2. Ajouter l'URL dans `.env` :
```env
SUPPORT_WEBHOOK_URL=https://discord.com/api/webhooks/XXX/YYY
```

Le bot détecte automatiquement Discord et envoie des embeds colorés.

---

#### **Option C : Webhook Custom**

Pour votre propre système (n8n, Zapier, Make, etc.) :

```env
SUPPORT_WEBHOOK_URL=https://votre-systeme.com/webhook/support
```

**Format JSON envoyé :**
```json
{
  "type": "support_transfer",
  "customer": {
    "name": "Samuel HOUSSOU",
    "email": "samuel@example.com"
  },
  "reason": "demande de remboursement",
  "message": "Je veux un remboursement pour ma commande",
  "conversation_id": "conv_1234567890",
  "metadata": {
    "orders_count": 3,
    "total_spent": 15000,
    "has_licenses": true
  },
  "timestamp": "2026-02-15T03:30:00"
}
```

---

## 🔧 Configuration complète

Exemple de `.env` avec toutes les options :

```env
# Email de l'équipe support (reçoit les alertes)
SUPPORT_EMAIL=support@chariow.com

# Webhook optionnel (Slack/Discord/Custom)
SUPPORT_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK

# SMTP déjà configuré pour OTP (réutilisé pour les notifications)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=mauricecodjo224@gmail.com
SMTP_PASSWORD=bavu buwt qvsp dixm
```

---

## 🧪 Test manuel

Tester un transfert avec curl :

```bash
# 1. Obtenir l'OTP pour un client existant
curl -X POST http://localhost:8080/webhook/support-chat \
  -H "Content-Type: application/json" \
  -d '{"email":"client@example.com","message":"Bonjour"}'

# 2. Envoyer un message qui déclenche un transfert (avec session valide)
curl -X POST http://localhost:8080/webhook/support-chat \
  -H "Content-Type: application/json" \
  -d '{
    "email":"client@example.com",
    "message":"Je veux un remboursement",
    "session_token":"VOTRE_TOKEN",
    "conversation_id":"test_001"
  }'
```

Vous devriez recevoir une notification email et/ou webhook !

---

## 📊 Cas de transfert automatique

Le bot transfère dans ces situations :

- ❌ Demandes de remboursement
- ❌ Modification/annulation de commande
- ❌ Changement d'informations compte
- ❌ Problèmes techniques complexes
- ❌ Client frustré ou insatisfait
- ❌ Demande explicite ("je veux parler à un humain")

---

## 🎨 Personnalisation

Les templates d'email et webhook sont dans :
- `app/services/notification_service.py`

Vous pouvez modifier :
- Le design HTML de l'email
- Le format des messages Slack/Discord
- Les champs envoyés dans les metadata

---

## 🔒 Sécurité

- Ne jamais commit le `.env` avec vos vraies clés
- Utiliser HTTPS pour les webhooks
- Vérifier les signatures webhook si possible (Slack, Discord)
