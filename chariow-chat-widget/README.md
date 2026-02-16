# 💬 Chariow Chat Widget

Widget de chat moderne avec React et Tailwind CSS pour le support client Chariow.

## ✨ Fonctionnalités

- 🎨 Design moderne et élégant avec Tailwind CSS
- 💫 Animations fluides et naturelles
- 📱 Responsive (fonctionne sur mobile)
- ⚡ Connexion directe au webhook n8n
- 🤖 Support IA avec ChatGPT
- 👤 Interface conversationnelle intuitive
- 📧 Collecte d'email avant conversation
- 🔄 Indicateur de chargement
- ⏰ Horodatage des messages

## 🚀 Installation

```bash
cd chariow-chat-widget
npm install
```

## 🔧 Configuration

Modifiez l'URL du webhook dans `src/components/ChatWidget.jsx` :

```javascript
const WEBHOOK_URL = 'https://votre-instance-n8n.com/webhook/support-chat'
```

## 💻 Développement

```bash
npm run dev
```

Ouvrez [http://localhost:5173](http://localhost:5173) dans votre navigateur.

## 🏗️ Build pour Production

```bash
npm run build
```

Les fichiers optimisés seront dans le dossier `dist/`.

## 📦 Intégration sur votre site

### Option 1 : Build et déploiement complet

1. Build le projet : `npm run build`
2. Déployez le contenu du dossier `dist/` sur votre serveur
3. Accédez via votre domaine

### Option 2 : Intégrer comme iframe

Après le build, hébergez-le et ajoutez ceci sur votre site :

```html
<iframe 
  src="https://votre-domaine.com/chat-widget" 
  style="position: fixed; bottom: 0; right: 0; width: 400px; height: 650px; border: none; z-index: 9999;"
></iframe>
```

### Option 3 : Bundle comme composant

Copiez le dossier `src/components/ChatWidget.jsx` dans votre projet React existant et importez-le :

```jsx
import ChatWidget from './components/ChatWidget'

function App() {
  return (
    <>
      {/* Votre contenu */}
      <ChatWidget />
    </>
  )
}
```

## 🎨 Personnalisation

### Couleurs

Modifiez `tailwind.config.js` pour changer les couleurs :

```js
colors: {
  chariow: {
    primary: '#6366f1',    // Votre couleur principale
    secondary: '#8b5cf6',  // Couleur secondaire
    dark: '#1e1b4b',       // Couleur sombre
    light: '#f5f3ff',      // Couleur claire
  }
}
```

### Messages d'accueil

Modifiez le message initial dans `ChatWidget.jsx` :

```jsx
const [messages, setMessages] = useState([
  {
    id: 1,
    type: 'bot',
    text: 'Votre message personnalisé ici !',
    timestamp: new Date()
  }
])
```

## 📱 Responsive

Le widget s'adapte automatiquement :
- Desktop : 400px de large
- Mobile : Pleine largeur avec marges

## 🔒 Sécurité

- Validation d'email avant conversation
- HTTPS recommandé pour la production
- Pas de stockage local de données sensibles

## 🐛 Debug

Pour voir les logs de requêtes :

```javascript
// Dans ChatWidget.jsx, après la requête fetch :
console.log('Response:', data)
```

## 📞 Support

Pour toute question, contactez support@chariow.com

## 📄 Licence

MIT - Libre d'utilisation et de modification
