# 🎯 PLAN D'ACTION COMPLET - Bot Support Chariow
## Exactement comme le screenshot (interface + backend)

---

## 📊 VUE D'ENSEMBLE

**Ce qu'on va construire :**
```
Frontend (ce que vous avez) ↔ Webhook n8n ↔ Chariow API ↔ IA (Groq)
         ↓                                ↓                  ↓
   Interface chat            Récupération données      Réponses intelligentes
```

**Résultat final :**
- ✅ Bot qui reconnaît le client (Maurice)
- ✅ Affiche ses achats récents
- ✅ Donne les liens d'accès automatiquement
- ✅ Répond de façon personnalisée
- ✅ 24/7 en ligne sur DigitalOcean (gratuit avec GitHub Student)

---

## 🎓 PHASE 0 : ACTIVER GITHUB STUDENT PACK (10 minutes)

### **Étape 0.1 : Vérifier votre accès**

1. Allez sur https://education.github.com/pack
2. Vérifiez que vous avez bien le badge "Student"
3. Si non, postulez avec votre carte étudiante

### **Étape 0.2 : Activer DigitalOcean (200$ gratuits)**

1. Sur GitHub Student Pack, cherchez **DigitalOcean**
2. Cliquez sur **"Get access to DigitalOcean"**
3. Créez un compte DigitalOcean avec votre email étudiant
4. **200$ de crédits** seront ajoutés automatiquement
5. Valable **1 an** (largement suffisant pour votre bot)

**✅ Vous pouvez maintenant créer un VPS gratuitement !**

---

## 🌊 PHASE 1 : CRÉER LE VPS DIGITALOCEAN (15 minutes)

### **Étape 1.1 : Créer le Droplet (VPS)**

1. **Login sur DigitalOcean** : https://cloud.digitalocean.com
2. Cliquez sur **"Create"** → **"Droplets"**
3. **Configuration du Droplet :**

```
📍 Region : Frankfurt (Europe - plus proche du Bénin)
   Alternative : Amsterdam ou Londres

🖥️ Image : Ubuntu 24.04 LTS x64

💾 Plan : 
   ✅ Basic Plan
   ✅ Regular CPU
   ✅ 1GB RAM / 1 CPU / 25GB SSD (6$/mois)
   OU
   ✅ 2GB RAM / 1 CPU / 50GB SSD (12$/mois) - Recommandé

🔐 Authentication :
   ✅ SSH Key (Recommandé - plus sécurisé)
   OU
   ✅ Password (Plus simple pour débuter)

📛 Hostname : chariow-bot-n8n

✨ Options additionnelles :
   ☑ IPv6
   ☑ Monitoring (gratuit)
```

4. **Cliquez sur "Create Droplet"**
5. **Attendez 1-2 minutes** que le Droplet soit créé
6. **Copiez l'IP publique** (ex: 164.92.123.45)

**💰 Coût : 0$ (couvert par vos 200$ gratuits)**

---

### **Étape 1.2 : Se connecter au VPS**

#### **Sur Linux/Mac :**
```bash
ssh root@VOTRE_IP_PUBLIQUE
# Remplacez VOTRE_IP_PUBLIQUE par l'IP du Droplet
```

#### **Sur Windows :**

**Option A : PowerShell (Windows 10+)**
```powershell
ssh root@VOTRE_IP_PUBLIQUE
```

**Option B : PuTTY**
1. Téléchargez PuTTY : https://www.putty.org
2. Host Name : VOTRE_IP_PUBLIQUE
3. Port : 22
4. Cliquez sur "Open"

**Première connexion :**
```
Are you sure you want to continue connecting? → Tapez "yes"
Password: → Entrez le mot de passe du Droplet
```

**✅ Vous êtes maintenant dans votre VPS !**

---

## 🐳 PHASE 2 : INSTALLER n8n + DOCKER (20 minutes)

### **Étape 2.1 : Mise à jour du système**

```bash
# Connectez-vous en SSH à votre VPS
# Puis exécutez ces commandes :

# Mise à jour
apt update && apt upgrade -y

# Installer les outils nécessaires
apt install -y curl git vim
```

### **Étape 2.2 : Installer Docker**

```bash
# Installation automatique de Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Démarrer Docker
systemctl start docker
systemctl enable docker

# Vérifier que Docker fonctionne
docker --version
# Devrait afficher : Docker version 24.x.x
```

### **Étape 2.3 : Installer Docker Compose**

```bash
# Télécharger Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# Rendre exécutable
chmod +x /usr/local/bin/docker-compose

# Vérifier
docker-compose --version
# Devrait afficher : Docker Compose version v2.x.x
```

### **Étape 2.4 : Créer la structure n8n**

```bash
# Créer le dossier pour n8n
mkdir -p /opt/n8n
cd /opt/n8n

# Créer le fichier docker-compose.yml
nano docker-compose.yml
```

**Collez ce contenu dans le fichier :**

```yaml
version: '3.8'

services:
  n8n:
    image: n8nio/n8n:latest
    container_name: n8n
    restart: unless-stopped
    ports:
      - "5678:5678"
    environment:
      - N8N_HOST=VOTRE_IP_PUBLIQUE
      - N8N_PORT=5678
      - N8N_PROTOCOL=http
      - NODE_ENV=production
      - WEBHOOK_URL=http://VOTRE_IP_PUBLIQUE:5678/
      - GENERIC_TIMEZONE=Africa/Porto-Novo
      - N8N_DIAGNOSTICS_ENABLED=false
      - N8N_PERSONALIZATION_ENABLED=true
      - EXECUTIONS_DATA_SAVE_ON_SUCCESS=all
      - EXECUTIONS_DATA_SAVE_ON_ERROR=all
      - EXECUTIONS_DATA_PRUNE=true
      - EXECUTIONS_DATA_MAX_AGE=168
    volumes:
      - n8n_data:/home/node/.n8n

volumes:
  n8n_data:
    driver: local
```

**⚠️ IMPORTANT : Remplacez `VOTRE_IP_PUBLIQUE` par l'IP réelle de votre Droplet !**

**Sauvegarder le fichier :**
- Ctrl+O (pour save)
- Enter (confirmer)
- Ctrl+X (pour quitter)

### **Étape 2.5 : Lancer n8n**

```bash
# Démarrer n8n avec Docker Compose
docker-compose up -d

# Vérifier que n8n tourne
docker ps
# Vous devriez voir un conteneur "n8n" avec status "Up"

# Voir les logs (optionnel)
docker logs n8n -f
# Ctrl+C pour quitter les logs
```

**✅ n8n est maintenant en ligne !**

**Accédez à n8n :**
- Ouvrez votre navigateur
- Allez sur : `http://VOTRE_IP_PUBLIQUE:5678`
- Créez votre compte n8n (email + password)

---

### **Étape 2.6 : Installer le node Chariow**

```bash
# Entrer dans le conteneur n8n
docker exec -it n8n /bin/sh

# Installer le node Chariow
cd /home/node/.n8n
npm install n8n-nodes-chariow

# Sortir du conteneur
exit

# Redémarrer n8n pour charger le node
docker restart n8n

# Attendre 30 secondes
sleep 30
```

**✅ Le node Chariow est installé !**

Vérifiez dans n8n → Créer un node → Cherchez "Chariow" → Devrait apparaître ✅

---

## 🔧 PHASE 3 : CONFIGURER LE WORKFLOW n8n (30 minutes)

### **Étape 3.1 : Obtenir votre clé API Chariow**

1. Allez sur https://app.chariow.com
2. **Paramètres** → **Développeurs** → **Clés API**
3. Cliquez sur **"Créer une clé API"**
4. Nom : "Bot Support n8n"
5. **Copiez la clé** (commence par `sk_...`)

### **Étape 3.2 : Obtenir votre clé API Groq (IA gratuite)**

1. Allez sur https://console.groq.com/keys
2. Créez un compte (email + password)
3. Cliquez sur **"Create API Key"**
4. Nom : "Chariow Support Bot"
5. **Copiez la clé** (commence par `gsk_...`)

### **Étape 3.3 : Importer le workflow dans n8n**

1. **Ouvrez n8n** : `http://VOTRE_IP_PUBLIQUE:5678`
2. Cliquez sur **"Workflows"** → **"Add Workflow"**
3. Cliquez sur **"..."** (3 points) → **"Import from File"**
4. Sélectionnez le fichier **`chariow-support-bot-workflow.json`** que je vous ai fourni
5. Cliquez sur **"Import"**

### **Étape 3.4 : Configurer les credentials**

#### **A. Credential Chariow**

1. Ouvrez le node **"Get Customer Data from Chariow"**
2. Cliquez sur **"Select Credential"** → **"Create New"**
3. Type : **Chariow API** (devrait apparaître)
4. API Key : **Collez votre clé Chariow** (sk_...)
5. **Save**

#### **B. Credential Groq (IA)**

1. Ouvrez le node **"Groq AI Analysis"** (ou Claude AI Analysis)
2. Changez l'URL en : `https://api.groq.com/openai/v1/chat/completions`
3. Credential : **Header Auth**
   - Name : `Authorization`
   - Value : `Bearer gsk_VOTRE_CLE_GROQ`
4. Dans le Body JSON, changez :
   ```json
   "model": "llama-3.1-70b-versatile"
   ```

#### **C. Modifier le node Extract Response**

Dans le code JavaScript, changez :

```javascript
// ANCIEN (pour Claude)
const responseText = claudeResponse.content[0].text;

// NOUVEAU (pour Groq)
const responseText = claudeResponse.choices[0].message.content;
```

### **Étape 3.5 : Personnaliser les contacts support**

Dans le node **"Send Transfer Response"**, modifiez :

```json
{
  "support_contact": {
    "whatsapp": "+22912345678",        ← VOTRE NUMÉRO
    "email": "support@votresite.com",  ← VOTRE EMAIL
    "phone": "+229 XX XX XX XX"        ← VOTRE TEL
  }
}
```

### **Étape 3.6 : Activer le workflow**

1. **Sauvegardez** : Ctrl+S ou bouton "Save"
2. **Activez** : Toggle "Inactive" → "Active" (devient vert)
3. **Copiez l'URL du webhook** :
   - Ouvrez le premier node "Webhook"
   - Copiez l'URL Production
   - Format : `http://VOTRE_IP:5678/webhook/support-chat`

**✅ Votre workflow est prêt !**

---

## 🎨 PHASE 4 : CONNECTER VOTRE FRONTEND (20 minutes)

### **Étape 4.1 : Localiser votre code frontend**

D'après le screenshot, vous avez déjà une interface. Trouvez le fichier JavaScript du chat.

Cherchez une fonction qui envoie les messages (probablement nommée `sendMessage` ou similaire).

### **Étape 4.2 : Modifier le code pour appeler n8n**

Remplacez ou ajoutez cette fonction dans votre code frontend :

```javascript
// Configuration
const WEBHOOK_URL = 'http://VOTRE_IP_DIGITALOCEAN:5678/webhook/support-chat';

// Fonction pour envoyer un message au bot
async function sendMessageToBot(userEmail, userMessage) {
  try {
    // Afficher "typing..." dans le chat
    showTypingIndicator();
    
    // Appeler le webhook n8n
    const response = await fetch(WEBHOOK_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        email: userEmail,
        message: userMessage
      })
    });
    
    const data = await response.json();
    
    // Cacher "typing..."
    hideTypingIndicator();
    
    // Afficher la réponse du bot
    if (data.type === 'resolved') {
      // Problème résolu
      displayBotMessage(data.message);
      
    } else if (data.type === 'transfer') {
      // Transfert vers support humain
      displayBotMessage(data.message);
      displaySupportButtons(data.support_contact);
    }
    
  } catch (error) {
    console.error('Erreur bot:', error);
    hideTypingIndicator();
    displayBotMessage("Désolé, une erreur s'est produite. Veuillez réessayer.");
  }
}

// Fonction pour afficher les boutons de contact
function displaySupportButtons(contacts) {
  const buttonsHTML = `
    <div class="support-buttons">
      <a href="https://wa.me/${contacts.whatsapp}" target="_blank" class="support-btn">
        📱 WhatsApp
      </a>
      <a href="mailto:${contacts.email}" class="support-btn">
        📧 Email
      </a>
    </div>
  `;
  // Ajoutez buttonsHTML à votre interface
  appendToChat(buttonsHTML);
}
```

### **Étape 4.3 : Gérer l'identification du client**

Dans votre interface, vous devez demander l'email du client.

**Option A : Demander au début de la conversation**

```javascript
// Au démarrage du chat
let customerEmail = null;

function startChat() {
  if (!customerEmail) {
    displayBotMessage("Bonjour ! 👋 Pour mieux vous aider, quel est votre email d'achat ?");
    waitForEmail();
  }
}

function waitForEmail() {
  // Quand le client envoie son email
  onUserMessage((message) => {
    if (isValidEmail(message)) {
      customerEmail = message;
      displayBotMessage(`Merci ! Je vérifie vos informations...`);
      // Maintenant on peut utiliser le bot
      enableBotConversation();
    } else {
      displayBotMessage("Cet email semble invalide. Pouvez-vous vérifier ?");
    }
  });
}
```

**Option B : Si le client est déjà connecté**

```javascript
// Récupérer l'email depuis votre système d'auth
const customerEmail = getCurrentUserEmail(); // Votre fonction existante

// Utiliser directement
sendMessageToBot(customerEmail, userMessage);
```

### **Étape 4.4 : Exemple complet d'intégration**

```javascript
// Variables globales
const WEBHOOK_URL = 'http://VOTRE_IP:5678/webhook/support-chat';
let customerEmail = null;
let conversationStarted = false;

// Initialisation du chat
function initChat() {
  displayBotMessage("Bonjour ! 👋 Je suis votre assistant support Chariow.");
  setTimeout(() => {
    displayBotMessage("Quel est votre email d'achat pour que je puisse vous aider ?");
  }, 1000);
}

// Quand l'utilisateur envoie un message
function onUserSendMessage(message) {
  // Afficher le message de l'utilisateur
  displayUserMessage(message);
  
  if (!customerEmail) {
    // Premier message = email
    if (isValidEmail(message)) {
      customerEmail = message;
      displayBotMessage("Merci ! Je vérifie vos informations... ⏳");
      // Faire une première requête pour charger les données
      sendMessageToBot(customerEmail, "Bonjour");
    } else {
      displayBotMessage("Cet email semble invalide. Pouvez-vous le vérifier ?");
    }
  } else {
    // Messages suivants
    sendMessageToBot(customerEmail, message);
  }
}

// Fonction principale d'envoi
async function sendMessageToBot(email, message) {
  showTypingIndicator();
  
  try {
    const response = await fetch(WEBHOOK_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, message })
    });
    
    const data = await response.json();
    
    hideTypingIndicator();
    
    // Extraire le message (peut contenir du markdown)
    const botMessage = data.message || data.response;
    
    // Afficher avec formatage
    displayBotMessage(botMessage);
    
    // Si transfert, afficher les boutons
    if (data.type === 'transfer') {
      displaySupportButtons(data.support_contact);
    }
    
  } catch (error) {
    console.error('Erreur:', error);
    hideTypingIndicator();
    displayBotMessage("😔 Une erreur s'est produite. Veuillez réessayer.");
  }
}

// Helpers
function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function showTypingIndicator() {
  const typing = document.createElement('div');
  typing.className = 'typing-indicator';
  typing.id = 'typing';
  typing.innerHTML = '<span></span><span></span><span></span>';
  document.getElementById('messages').appendChild(typing);
  scrollToBottom();
}

function hideTypingIndicator() {
  const typing = document.getElementById('typing');
  if (typing) typing.remove();
}

function displayBotMessage(text) {
  // Convertir les liens en cliquables
  const textWithLinks = text.replace(
    /(https?:\/\/[^\s]+)/g, 
    '<a href="$1" target="_blank">$1</a>'
  );
  
  const messageDiv = document.createElement('div');
  messageDiv.className = 'message bot';
  messageDiv.innerHTML = `<div class="content">${textWithLinks}</div>`;
  document.getElementById('messages').appendChild(messageDiv);
  scrollToBottom();
}

function displayUserMessage(text) {
  const messageDiv = document.createElement('div');
  messageDiv.className = 'message user';
  messageDiv.innerHTML = `<div class="content">${text}</div>`;
  document.getElementById('messages').appendChild(messageDiv);
  scrollToBottom();
}

function scrollToBottom() {
  const messages = document.getElementById('messages');
  messages.scrollTop = messages.scrollHeight;
}
```

---

## 🔐 PHASE 5 : SÉCURISER ET OPTIMISER (20 minutes)

### **Étape 5.1 : Installer un pare-feu (UFW)**

```bash
# Activer UFW
ufw allow OpenSSH
ufw allow 5678/tcp
ufw enable

# Vérifier le statut
ufw status
```

### **Étape 5.2 : Installer HTTPS avec Let's Encrypt (Optionnel mais recommandé)**

**Pourquoi ?** Navigateurs modernes bloquent les requêtes HTTP depuis HTTPS.

```bash
# Installer Nginx
apt install -y nginx

# Installer Certbot
apt install -y certbot python3-certbot-nginx

# Obtenir un certificat SSL (nécessite un domaine)
# Si vous n'avez pas de domaine, sautez cette étape
certbot --nginx -d votredomaine.com
```

### **Étape 5.3 : Configuration Nginx reverse proxy**

```bash
# Éditer la config Nginx
nano /etc/nginx/sites-available/n8n
```

Collez :

```nginx
server {
    listen 80;
    server_name VOTRE_IP_OU_DOMAINE;

    location / {
        proxy_pass http://localhost:5678;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

```bash
# Activer le site
ln -s /etc/nginx/sites-available/n8n /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx
```

### **Étape 5.4 : Monitoring et logs**

```bash
# Voir les logs n8n en temps réel
docker logs n8n -f

# Voir l'utilisation des ressources
docker stats n8n

# Redémarrer n8n si nécessaire
docker restart n8n
```

---

## ✅ PHASE 6 : TESTS COMPLETS (15 minutes)

### **Test 1 : Webhook fonctionne**

```bash
curl -X POST http://VOTRE_IP:5678/webhook/support-chat \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","message":"Test"}'
```

**Résultat attendu :** Réponse JSON du bot

### **Test 2 : Avec un vrai client**

```bash
curl -X POST http://VOTRE_IP:5678/webhook/support-chat \
  -H "Content-Type: application/json" \
  -d '{
    "email":"VRAI_CLIENT@EMAIL.COM",
    "message":"Bonjour, j ai besoin d aide"
  }'
```

**Résultat attendu :** Bot reconnaît le client et ses achats

### **Test 3 : Depuis votre interface web**

1. Ouvrez votre interface chat (localhost:5173)
2. Entrez un email client réel
3. Envoyez un message
4. Vérifiez que le bot répond

### **Test 4 : Transfert support**

```bash
curl -X POST http://VOTRE_IP:5678/webhook/support-chat \
  -H "Content-Type: application/json" \
  -d '{
    "email":"client@test.com",
    "message":"Je veux un remboursement"
  }'
```

**Résultat attendu :** Bot transfère et affiche les contacts support

---

## 📊 CHECKLIST FINALE

### **Infrastructure :**
- [ ] Droplet DigitalOcean créé (IP copiée)
- [ ] SSH fonctionne
- [ ] Docker installé
- [ ] n8n tourne (accessible sur IP:5678)
- [ ] Node Chariow installé dans n8n

### **Configuration n8n :**
- [ ] Workflow importé
- [ ] Credential Chariow configuré
- [ ] Credential Groq configuré
- [ ] Contacts support personnalisés
- [ ] Workflow activé (toggle vert)
- [ ] URL webhook copiée

### **Frontend :**
- [ ] Code modifié pour appeler le webhook
- [ ] Gestion de l'email client implémentée
- [ ] Messages bot affichés correctement
- [ ] Boutons support fonctionnels

### **Tests :**
- [ ] Test cURL réussi
- [ ] Test avec vrai client réussi
- [ ] Test depuis interface réussi
- [ ] Test transfert support réussi

### **Sécurité :**
- [ ] Pare-feu UFW activé
- [ ] Nginx configuré (optionnel)
- [ ] HTTPS configuré (optionnel)

---

## 🎯 RÉSULTAT FINAL

Votre bot support Chariow est maintenant :

✅ **En ligne 24/7** sur DigitalOcean (gratuit avec GitHub Student)  
✅ **Connecté à Chariow** (reconnaît les clients et leurs achats)  
✅ **Intelligent** (répond via Groq IA)  
✅ **Personnalisé** (comme dans votre screenshot)  
✅ **Sécurisé** (pare-feu + HTTPS optionnel)  

**Conversation type :**
```
User : Bonjour
Bot : Bonjour Maurice ! 👋
      Je vois que tu as acheté "Pack Templates Notion" le 10 février.
      Voici ton lien d'accès : 📦 Télécharger le pack ➜
      
User : Super merci !
Bot : Avec plaisir ! 😊 N'hésite pas si tu as d'autres questions !
```

---

## 🆘 EN CAS DE PROBLÈME

### **Le webhook ne répond pas**
```bash
# Vérifier que n8n tourne
docker ps

# Voir les logs
docker logs n8n -f

# Redémarrer n8n
docker restart n8n
```

### **Le bot ne reconnaît pas le client**
- Vérifiez que l'email existe dans Chariow
- Vérifiez le credential Chariow dans n8n
- Testez le node "Get Customer Data" manuellement

### **L'IA ne répond pas**
- Vérifiez la clé API Groq
- Vérifiez que le model est bien "llama-3.1-70b-versatile"
- Testez le node "Groq AI Analysis" manuellement

### **Le frontend ne se connecte pas**
- Vérifiez l'URL webhook (http://IP:5678/webhook/...)
- Désactivez CORS temporairement pour tester
- Vérifiez la console navigateur (F12)

---

## 💰 COÛTS MENSUELS

**Avec GitHub Student Pack :**
- DigitalOcean : **0$ pendant 1 an** (200$ de crédits)
- Groq API : **0$ (gratuit illimité)**
- Node Chariow : **0$ (open source)**

**Après 1 an :**
- DigitalOcean : 6-12$/mois (ou migrez vers Hetzner 4€/mois)
- Groq : Toujours gratuit

**Total : GRATUIT pendant 1 an, puis 4-12€/mois**

---

## 📞 SUPPORT

**DigitalOcean :**
- Docs : https://docs.digitalocean.com
- Community : https://www.digitalocean.com/community

**n8n :**
- Docs : https://docs.n8n.io
- Community : https://community.n8n.io

**Chariow :**
- Docs : https://chariow.dev
- Support : https://help.chariow.com

---

## 🎉 FÉLICITATIONS !

Vous avez maintenant un bot support professionnel qui :
- Reconnaît vos clients
- Donne les accès automatiquement
- Répond intelligemment 24/7
- Transfère les cas complexes
- Tourne gratuitement pendant 1 an

**Prochaine étape :** Améliorez le prompt IA selon vos besoins spécifiques ! 🚀
