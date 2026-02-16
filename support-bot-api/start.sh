#!/bin/bash

# Script de démarrage du Bot Support Chariow

echo "🚀 Démarrage du Bot Support Chariow..."

# Activer l'environnement virtuel si présent
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Installer les dépendances si nécessaire
if [ ! -f ".deps_installed" ]; then
    echo "📦 Installation des dépendances..."
    pip install -r requirements.txt
    touch .deps_installed
fi

# Démarrer le serveur
echo "✅ Serveur démarré sur http://localhost:5678"
echo "📍 Endpoint webhook: http://localhost:5678/webhook/support-chat"
echo ""
uvicorn app.main:app --host 0.0.0.0 --port 5678 --reload
