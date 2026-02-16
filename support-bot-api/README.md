# 🤖 Bot Support Chariow - API Python

Bot support autonome pour vendeurs Chariow avec vérification OTP et IA Groq.

## 🚀 Démarrage rapide

### 1. Créer un environnement virtuel
```bash
cd support-bot-api
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
```

### 2. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 3. Configurer les variables d'environnement
Éditer le fichier `.env` avec vos clés API :
- `CHARIOW_API_KEY` - Clé API Chariow
- `GROQ_API_KEY` - Clé API Groq
- `SMTP_PASSWORD` - Mot de passe d'application Gmail (optionnel)

### 4. Démarrer le serveur
```bash
uvicorn app.main:app --host 0.0.0.0 --port 5678 --reload
```

Ou avec le script :
```bash
chmod +x start.sh
./start.sh
```

## 📍 Endpoints

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/` | GET | Statut du service |
| `/health` | GET | Vérification de santé |
| `/webhook/support-chat` | POST | Chat support principal |

## 🔄 Flux de fonctionnement

```
Client envoie message
        ↓
   Email valide ?
        ↓
   Session valide ?
   ├── OUI → Appel API Chariow → Réponse IA
   └── NON → Code OTP fourni ?
             ├── OUI → Valider OTP → Créer session → Réponse IA
             └── NON → Envoyer OTP par email
```

## 🔧 Structure du projet

```
support-bot-api/
├── app/
│   ├── __init__.py
│   ├── main.py           # Application FastAPI
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py    # Modèles Pydantic
│   └── services/
│       ├── __init__.py
│       ├── chariow_service.py  # API Chariow
│       ├── otp_service.py      # OTP & Sessions
│       └── groq_service.py     # IA Groq
├── .env                  # Configuration
├── requirements.txt
├── start.sh
└── README.md
```

## 🔐 Sécurité

- OTP expire après 5 minutes
- Maximum 3 tentatives par code
- Maximum 5 codes par heure par email
- Sessions JWT signées, expirent après 1 heure

## 🎨 Compatibilité Widget

Le bot expose le même endpoint que n8n (`/webhook/support-chat`) avec le même format de réponse. Le widget React existant fonctionne sans modification.
