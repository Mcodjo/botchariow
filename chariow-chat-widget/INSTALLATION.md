# 🚀 Guide d'Installation Rapide

## 📦 Option 1 : React App (Recommandé)

### Installation en 3 étapes

```bash
# 1. Installer les dépendances
cd chariow-chat-widget
npm install

# 2. Configurer l'URL du webhook
# Éditez src/components/ChatWidget.jsx ligne 6
const WEBHOOK_URL = 'https://votre-n8n.com/webhook/support-chat'

# 3. Lancer en développement
npm run dev
```

Ouvrez http://localhost:5173 🎉

### Build Production

```bash
npm run build
# Les fichiers sont dans dist/
```

---

## 🌐 Option 2 : HTML Standalone (Sans React)

**Pour un déploiement ultra-rapide sans Node.js**

1. Ouvrez `standalone.html` dans un éditeur
2. Modifiez la ligne 43 :
   ```javascript
   const WEBHOOK_URL = 'https://votre-n8n.com/webhook/support-chat';
   ```
3. Uploadez `standalone.html` sur votre serveur
4. Accédez via `https://votre-site.com/standalone.html`

**Ou intégrez-le directement sur votre page HTML existante !**

Copiez tout le code entre `<div id="chatWidget"></div>` et `</script>` et collez-le avant `</body>` sur votre page.

---

## 🔗 Option 3 : WordPress (Code HTML simple)

1. Allez dans **Apparence > Éditeur de thème**
2. Ouvrez `footer.php`
3. Avant `</body>`, ajoutez :

```html
<!-- Chariow Chat Widget -->
<script src="https://cdn.tailwindcss.com"></script>
<div id="chatWidget"></div>
<script>
  // Coller tout le code JavaScript du standalone.html ici
</script>
```

---

## ⚙️ Configuration du Webhook n8n

**Dans n8n :**
1. Activez votre workflow
2. Copiez l'URL du webhook (exemple : `https://xxx.app.n8n.cloud/webhook/support-chat`)
3. Collez cette URL dans la configuration du widget

**IMPORTANT : Assurez-vous que le workflow est ACTIF (toggle vert)**

---

## 🎨 Personnalisation Rapide

### Changer les couleurs (React)

Dans `tailwind.config.js` :

```js
colors: {
  chariow: {
    primary: '#votre-couleur',
    secondary: '#votre-couleur2',
  }
}
```

### Changer le message d'accueil

Dans `ChatWidget.jsx` ou `standalone.html`, cherchez :

```javascript
text: 'Bonjour ! 👋 Je suis votre assistant...'
```

Et remplacez par votre texte.

---

## ❓ Problèmes Courants

### Le chat ne répond pas
- ✅ Vérifiez que le workflow n8n est ACTIF
- ✅ Vérifiez l'URL du webhook (pas de typo)
- ✅ Ouvrez la console du navigateur (F12) pour voir les erreurs

### Erreur CORS
Si vous voyez une erreur `CORS`, ajoutez dans n8n :
- Settings du node Webhook → Options → Allowed Origins → `*`

### Le design ne s'affiche pas
- ✅ Assurez-vous que Tailwind CSS est bien chargé
- ✅ Vérifiez que les classes CSS ne sont pas en conflit avec votre site

---

## 📞 Support

Besoin d'aide ? Contactez support@chariow.com

---

## ✅ Checklist de Déploiement

- [ ] Workflow n8n configuré et ACTIF
- [ ] URL du webhook correcte dans le widget
- [ ] API ChatGPT configurée avec la bonne clé
- [ ] API Chariow configurée
- [ ] Widget testé en local
- [ ] Build production créé
- [ ] Déployé sur le serveur
- [ ] Testé en production

**Félicitations ! 🎉 Votre chat bot est en ligne !**
