# 🗄️ Guide d'Intégration PostgreSQL pour le Bot Chariow

## 📋 Vue d'ensemble

Ce guide te permet de remplacer le stockage en mémoire (`staticData`) par PostgreSQL pour une persistance réelle des OTP et sessions.

---

## 🚀 Étape 1 : Démarrer les services Docker

```bash
cd /home/maurice/Téléchargements/bot

# Copier le fichier d'environnement
cp .env.example .env

# Éditer les variables (optionnel mais recommandé)
nano .env

# Arrêter l'ancien n8n si en cours
docker stop n8n 2>/dev/null || true
docker rm n8n 2>/dev/null || true

# Démarrer n8n + PostgreSQL
docker compose up -d

# Vérifier que tout tourne
docker compose ps

# Voir les logs
docker compose logs -f
```

**Attendre ~30 secondes** que PostgreSQL s'initialise et crée les tables.

---

## 🔧 Étape 2 : Configurer le Credential PostgreSQL dans n8n

1. **Ouvrir n8n** : http://localhost:5678
2. **Aller dans** : Settings → Credentials → Add Credential
3. **Type** : `Postgres`
4. **Configuration** :

   | Champ | Valeur |
   |-------|--------|
   | Host | `postgres` (nom du service Docker) |
   | Database | `chariow_bot` |
   | User | `chariow` |
   | Password | `ChariowBot2024!` (ou ta valeur .env) |
   | Port | `5432` |
   | SSL | `disable` (réseau Docker local) |

5. **Nom du credential** : `Chariow Bot PostgreSQL`
6. **Test & Save**
7. **⚠️ IMPORTANT** : Copiez l'ID du credential affiché dans l'URL (ex: `abc123xyz`)

---

## 🔄 Étape 3 : Mettre à jour le Workflow

### ✅ Les nodes PostgreSQL sont déjà intégrés !

Le fichier `Support Bot pour vendeurs Chariow (avec OTP)(1).json` contient déjà tous les nodes PostgreSQL configurés :

- **DB - Check Session** : Vérifie si la session est valide
- **DB - Get OTP** : Récupère le code OTP existant
- **DB - Create Session** : Crée une nouvelle session après validation OTP
- **DB - Increment Attempts** : Incrémente le compteur de tentatives échouées
- **DB - Check Existing OTP** : Vérifie si un OTP est déjà en attente
- **DB - Insert OTP** : Enregistre un nouveau code OTP

### Configuration du Credential ID

Les nodes référencent `"id": "TO_CONFIGURE"`. Remplacez par l'ID de votre credential :

```bash
# Remplacez abc123xyz par votre vrai ID
sed -i 's/TO_CONFIGURE/abc123xyz/g' "Support Bot pour vendeurs Chariow (avec OTP)(1).json"
```

### Import du workflow

```bash
# Dans n8n, importez le fichier :
# Settings → Import from File → Sélectionner le fichier JSON
```

---

## 📚 Architecture du Workflow (obsolète - gardé pour référence)

### Architecture modifiée

```
Webhook → Extract Data → Check Session (Postgres) → [Si invalide] → Check OTP ou Generate OTP
                              ↓
                         [Si valide] → Get Customer → IA → Response
```

### 3.1. Créer le node "Check Session" (Postgres)

1. **Ajouter un node** : `Postgres` (rechercher dans les nodes)
2. **Credential** : Sélectionner `Chariow Bot PostgreSQL`
3. **Operation** : `Execute Query`
4. **Query** :

```sql
SELECT * FROM sessions 
WHERE email = '{{ $json.customer_email }}'
  AND session_token = '{{ $json.session_token }}'
  AND expires_at > NOW()
LIMIT 1;
```

5. **Nom** : `Check Existing Session`

### 3.2. Créer le node "Check OTP" (Postgres)

Si l'utilisateur envoie un code OTP :

```sql
SELECT * FROM otp_codes 
WHERE email = '{{ $json.customer_email }}'
  AND code = '{{ $json.otp_code }}'
  AND expires_at > NOW()
  AND attempts < 3
LIMIT 1;
```

### 3.3. Créer le node "Generate OTP" (Postgres)

```sql
-- D'abord supprimer les anciens OTP pour cet email
DELETE FROM otp_codes WHERE email = '{{ $json.customer_email }}';

-- Puis insérer le nouveau
INSERT INTO otp_codes (email, code, expires_at, attempts)
VALUES (
  '{{ $json.customer_email }}',
  '{{ Math.floor(100000 + Math.random() * 900000) }}',
  NOW() + INTERVAL '5 minutes',
  0
)
RETURNING code, expires_at;
```

### 3.4. Créer le node "Create Session" (Postgres)

Après validation réussie de l'OTP :

```sql
-- Supprimer l'OTP utilisé
DELETE FROM otp_codes WHERE email = '{{ $json.customer_email }}';

-- Créer la session
INSERT INTO sessions (session_token, email, expires_at)
VALUES (
  '{{ require("crypto").randomBytes(32).toString("hex") }}',
  '{{ $json.customer_email }}',
  NOW() + INTERVAL '60 minutes'
)
RETURNING session_token, expires_at;
```

### 3.5. Créer le node "Increment OTP Attempts" (Postgres)

Si le code OTP est incorrect :

```sql
UPDATE otp_codes 
SET attempts = attempts + 1, updated_at = NOW()
WHERE email = '{{ $json.customer_email }}';
```

---

## 📝 Code JavaScript alternatif (Node Code hybride)

Si tu préfères garder un seul node `Code` qui orchestre les appels PostgreSQL, voici le code mis à jour.

**Crée d'abord les 2 nodes Postgres suivants connectés :**

1. `DB - Execute Query` : Un node Postgres générique
2. Plusieurs branches selon l'action

---

## ✅ Vérification

### Tester la connexion PostgreSQL

```bash
# Se connecter à PostgreSQL depuis le conteneur
docker exec -it chariow-postgres psql -U chariow -d chariow_bot

# Vérifier les tables
\dt

# Voir la structure
\d otp_codes
\d sessions

# Quitter
\q
```

### Tester le workflow

1. **Activer le workflow** dans n8n
2. **Faire une requête test** :

```bash
curl -X POST http://localhost:5678/webhook/support-chat \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "message": "Je veux accéder à ma commande"
  }'
```

3. **Vérifier dans PostgreSQL** qu'un OTP a été créé :

```bash
docker exec -it chariow-postgres psql -U chariow -d chariow_bot -c "SELECT * FROM otp_codes;"
```

---

## 🔄 Nettoyage automatique des données expirées

Ajoute un workflow n8n déclenché toutes les heures pour nettoyer :

1. **Trigger** : Schedule (every 1 hour)
2. **Node Postgres** :

```sql
SELECT cleanup_expired_data();
```

---

## 🛡️ Sécurité

- [ ] Change le mot de passe PostgreSQL dans `.env`
- [ ] Génère un vrai secret JWT : `openssl rand -base64 32`
- [ ] Ne commit jamais le fichier `.env` sur Git
- [ ] Active le pare-feu : `ufw allow 5678/tcp && ufw enable`

---

## 📁 Fichiers créés

| Fichier | Description |
|---------|-------------|
| `docker-compose.yml` | n8n + PostgreSQL |
| `init-db.sql` | Tables OTP, Sessions, Rate Limits |
| `.env.example` | Template des variables |
| `GUIDE-POSTGRESQL.md` | Ce guide |

---

## 🆘 Dépannage

### Erreur "Connection refused"
```bash
# Vérifier que PostgreSQL tourne
docker compose ps
docker compose logs postgres
```

### Erreur "Role does not exist"
```bash
# Recréer la base
docker compose down -v
docker compose up -d
```

### n8n ne démarre pas
```bash
docker compose logs n8n
```

---

Passe à l'étape suivante une fois que `docker compose ps` montre les deux services `Up` ! 🚀
