# 🤖 Bot Support Chariow - Présentation du Projet

## 📋 Vue d'ensemble

Un assistant support intelligent et autonome pour la boutique Chariow, capable de gérer automatiquement 80% des demandes clients courantes, avec transfert intelligent vers l'équipe support humain quand nécessaire.

---

## 🎯 Objectifs du projet

1. **Réduire la charge du support** - Automatiser les réponses aux questions fréquentes
2. **Disponibilité 24/7** - Le bot répond instantanément, même hors horaires
3. **Améliorer l'expérience client** - Réponses personnalisées avec accès aux données client
4. **Transferts qualifiés** - Quand un humain intervient, il a déjà tout le contexte

---

## ⚙️ Fonctionnalités principales

### 🔐 Vérification d'identité (OTP)
- Le client fournit son email
- Un code à 6 chiffres est envoyé par email (design professionnel)
- Session sécurisée de 24h après validation

### 💬 Conversations intelligentes (IA)
- Powered by **Groq AI** (modèle llama-3.3-70b-versatile)
- Accès aux données client en temps réel via API Chariow :
  - Commandes et historique d'achats
  - Licences actives et clés de licence
  - Informations compte client
- Recommandations personnalisées de produits

### 📦 Ce que le bot PEUT faire automatiquement
- Afficher les commandes et leur statut
- Fournir les clés de licence
- Donner les liens d'accès aux produits achetés
- Recommander des produits avec liens d'achat
- Répondre aux questions sur la boutique

### 🚨 Processus de remboursement (exemple de flux intelligent)
Quand un client demande un remboursement, le bot suit une procédure stricte :

```
Client: "Je veux un remboursement"
Bot: "Quel produit exactement ?" → affiche la liste des achats

Client: "La formation X"  
Bot: "Pourquoi souhaitez-vous un remboursement ?"

Client: "Le contenu ne me convient pas"
Bot: "Avez-vous eu l'occasion de l'utiliser ?"

Client: "Non, pas encore"
Bot: "Préférez-vous un remboursement ou un échange ?"

Client: "Un remboursement"
Bot: "Voici le récapitulatif de votre demande :
     📦 Produit: Formation X
     💰 Montant: 5000 XOF
     📝 Raison: Contenu ne convient pas
     → Je transfère à notre équipe. Réponse sous 24-48h !"
```

### 📤 Transfert vers support humain
Quand le bot transfère, l'équipe reçoit :
- **Email professionnel** avec tous les détails
- **Notification Slack/Discord** (si configuré)
- **Alerte temps réel** sur le panel admin
- **Historique complet** de la conversation
- **Contexte détaillé** : produit concerné, raison, actions déjà tentées

---

## 🏗️ Architecture technique

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (React)                         │
├─────────────────┬───────────────────────────────────────────┤
│  Widget Chat    │        Panel Admin                        │
│  (Port 5173)    │        (Port 3000)                        │
│  - Intégrable   │  - Dashboard stats                        │
│  - Responsive   │  - Transferts en attente                  │
│  - OTP UX       │  - Historique conversations               │
│                 │  - Configuration                          │
└────────┬────────┴───────────────────┬───────────────────────┘
         │                            │
         ▼                            ▼
┌─────────────────────────────────────────────────────────────┐
│                 BACKEND (FastAPI - Port 8080)               │
├─────────────────────────────────────────────────────────────┤
│  • API REST + WebSocket temps réel                          │
│  • Service OTP (envoi email + validation)                   │
│  • Service IA (Groq - génération réponses)                  │
│  • Service Chariow (API clients/commandes/produits)         │
│  • Service Notifications (Email/Slack/Discord/Webhook)      │
└────────┬────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│                 BASE DE DONNÉES (PostgreSQL)                │
├─────────────────────────────────────────────────────────────┤
│  • Conversations et messages                                │
│  • Transferts et leur statut                                │
│  • Statistiques d'utilisation                               │
│  • Sessions OTP                                             │
└─────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│                    SERVICES EXTERNES                        │
├─────────────────┬───────────────────────────────────────────┤
│  API Chariow    │  Groq AI          │  SMTP (Gmail)         │
│  - Clients      │  - LLM            │  - OTP emails         │
│  - Commandes    │  - Réponses       │  - Notifications      │
│  - Produits     │    intelligentes  │    transfert          │
│  - Licences     │                   │                       │
└─────────────────┴───────────────────┴───────────────────────┘
```

---

## 📊 Panel d'administration

Interface web pour l'équipe support avec :

| Section | Fonctionnalités |
|---------|-----------------|
| **Dashboard** | Stats temps réel (clients, conversations, transferts) |
| **Transferts** | Liste des demandes en attente, prise en charge, historique |
| **Configuration** | Paramètres du bot, webhooks, emails |

---

## 🚀 Stack technique

| Composant | Technologie |
|-----------|-------------|
| Backend | Python 3.11 + FastAPI |
| Frontend | React 18 + Vite + Tailwind CSS |
| IA | Groq Cloud (llama-3.3-70b-versatile) |
| Base de données | PostgreSQL 16 (Docker) |
| Emails | SMTP Gmail |
| Notifications | Slack / Discord / Webhooks |

---

## 💰 Coûts estimés

| Service | Coût |
|---------|------|
| Groq AI | **Gratuit** (tier gratuit généreux) |
| PostgreSQL | **Gratuit** (self-hosted Docker) |
| SMTP Gmail | **Gratuit** (avec compte Google) |
| Hébergement | À définir (VPS ~5-10€/mois) |

---

## 📈 Bénéfices attendus

1. **Gain de temps** : -70% de tickets support simples
2. **Satisfaction client** : Réponses instantanées 24/7
3. **Qualité des transferts** : L'humain a tout le contexte
4. **Données clients** : Accès direct aux infos Chariow
5. **Évolutif** : Facile d'ajouter de nouvelles fonctionnalités

---

## 🔜 Prochaines étapes possibles

- [ ] Tests en conditions réelles avec quelques clients
- [ ] Intégration widget sur le site Chariow
- [ ] Formation de l'équipe au panel admin
- [ ] Ajustement des réponses IA selon les retours
- [ ] Ajout de nouvelles fonctionnalités selon besoins

---

## 📞 Questions / Feedback

N'hésitez pas à partager vos remarques, suggestions ou questions !

**Points à discuter :**
1. Le flux de vérification OTP vous convient-il ?
2. Les informations envoyées lors des transferts sont-elles suffisantes ?
3. Y a-t-il d'autres cas d'usage à gérer automatiquement ?
4. Préférence pour les notifications (Email / Slack / Discord) ?

---

*Document généré le 15 février 2026*
