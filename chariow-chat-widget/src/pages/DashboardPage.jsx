import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import ChatWidget from '../components/ChatWidget'

const DashboardPage = () => {
  const { user, botConfig, updateBotConfig, logout } = useAuthStore()
  const navigate = useNavigate()
  const [activeTab, setActiveTab] = useState('general')
  const [showPreview, setShowPreview] = useState(false)
  const [saved, setSaved] = useState(false)
  
  // État local pour le formulaire
  const [formData, setFormData] = useState(botConfig)
  
  const handleChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }))
  }
  
  const handleSave = () => {
    updateBotConfig(formData)
    setSaved(true)
    setTimeout(() => setSaved(false), 3000)
  }
  
  const handleLogout = () => {
    logout()
    navigate('/')
  }
  
  const tabs = [
    { id: 'general', label: 'Général', icon: '⚙️' },
    { id: 'api', label: 'Clés API', icon: '🔑' },
    { id: 'appearance', label: 'Apparence', icon: '🎨' },
    { id: 'integration', label: 'Intégration', icon: '🔗' },
  ]
  
  const generateWidgetCode = () => {
    return `<!-- Widget Support Bot -->
<script>
  window.SUPPORT_BOT_CONFIG = {
    webhookUrl: "${formData.webhookUrl}",
    botName: "${formData.botName}",
    shopName: "${formData.shopName}",
    primaryColor: "${formData.primaryColor}",
    welcomeMessage: "${formData.welcomeMessage}"
  };
</script>
<script src="https://votre-domaine.com/widget.js" async></script>`
  }
  
  return (
    <div className="min-h-screen bg-slate-900">
      {/* Header */}
      <header className="bg-slate-800/50 border-b border-white/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <Link to="/" className="flex items-center gap-2">
              <span className="text-2xl">🤖</span>
              <span className="text-xl font-bold text-white">Support Bot</span>
            </Link>
            
            <div className="flex items-center gap-4">
              <button
                onClick={() => setShowPreview(true)}
                className="bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded-lg font-medium transition flex items-center gap-2"
              >
                👁️ Prévisualiser
              </button>
              <div className="flex items-center gap-3">
                <div className="text-right hidden sm:block">
                  <p className="text-white font-medium">{user?.name}</p>
                  <p className="text-gray-400 text-sm">{user?.email}</p>
                </div>
                <button
                  onClick={handleLogout}
                  className="bg-red-500/20 hover:bg-red-500/30 border border-red-500/50 text-red-400 hover:text-red-300 px-4 py-2 rounded-lg font-medium transition flex items-center gap-2"
                  title="Déconnexion"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
                    <polyline points="16,17 21,12 16,7" />
                    <line x1="21" y1="12" x2="9" y2="12" />
                  </svg>
                  <span className="hidden sm:inline">Déconnexion</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </header>
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid lg:grid-cols-4 gap-8">
          {/* Sidebar */}
          <div className="lg:col-span-1">
            <nav className="bg-slate-800/50 border border-white/10 rounded-xl p-4 space-y-2">
              {tabs.map(tab => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition text-left ${
                    activeTab === tab.id
                      ? 'bg-purple-600 text-white'
                      : 'text-gray-300 hover:bg-slate-700'
                  }`}
                >
                  <span>{tab.icon}</span>
                  <span>{tab.label}</span>
                </button>
              ))}
            </nav>
            
            {/* Stats rapides */}
            <div className="mt-6 bg-slate-800/50 border border-white/10 rounded-xl p-4">
              <h3 className="text-white font-semibold mb-4">📊 Statistiques</h3>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-gray-400">Conversations</span>
                  <span className="text-white font-medium">0</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">Résolues auto</span>
                  <span className="text-green-400 font-medium">0%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">Ce mois</span>
                  <span className="text-white font-medium">0</span>
                </div>
              </div>
            </div>
          </div>
          
          {/* Main content */}
          <div className="lg:col-span-3">
            <div className="bg-slate-800/50 border border-white/10 rounded-xl p-6">
              {/* Tab: Général */}
              {activeTab === 'general' && (
                <div className="space-y-6">
                  <div>
                    <h2 className="text-2xl font-bold text-white mb-2">Configuration générale</h2>
                    <p className="text-gray-400">Personnalisez l'identité de votre bot</p>
                  </div>
                  
                  <div className="grid md:grid-cols-2 gap-6">
                    <div>
                      <label className="block text-gray-300 text-sm font-medium mb-2">
                        Nom du bot
                      </label>
                      <input
                        type="text"
                        value={formData.botName}
                        onChange={(e) => handleChange('botName', e.target.value)}
                        className="w-full bg-slate-700/50 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-purple-500"
                        placeholder="Assistant"
                      />
                    </div>
                    
                    <div>
                      <label className="block text-gray-300 text-sm font-medium mb-2">
                        Nom de votre boutique
                      </label>
                      <input
                        type="text"
                        value={formData.shopName}
                        onChange={(e) => handleChange('shopName', e.target.value)}
                        className="w-full bg-slate-700/50 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-purple-500"
                        placeholder="Ma Boutique"
                      />
                    </div>
                  </div>
                  
                  <div>
                    <label className="block text-gray-300 text-sm font-medium mb-2">
                      Message de bienvenue
                    </label>
                    <textarea
                      value={formData.welcomeMessage}
                      onChange={(e) => handleChange('welcomeMessage', e.target.value)}
                      rows={3}
                      className="w-full bg-slate-700/50 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-purple-500"
                      placeholder="Bonjour ! 👋 Comment puis-je vous aider ?"
                    />
                  </div>
                  
                  <div className="grid md:grid-cols-2 gap-6">
                    <div>
                      <label className="block text-gray-300 text-sm font-medium mb-2">
                        Email de support
                      </label>
                      <input
                        type="email"
                        value={formData.supportEmail}
                        onChange={(e) => handleChange('supportEmail', e.target.value)}
                        className="w-full bg-slate-700/50 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-purple-500"
                        placeholder="support@votreboutique.com"
                      />
                    </div>
                    
                    <div>
                      <label className="block text-gray-300 text-sm font-medium mb-2">
                        WhatsApp support
                      </label>
                      <input
                        type="text"
                        value={formData.supportWhatsapp}
                        onChange={(e) => handleChange('supportWhatsapp', e.target.value)}
                        className="w-full bg-slate-700/50 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-purple-500"
                        placeholder="+229XXXXXXXX"
                      />
                    </div>
                  </div>
                </div>
              )}
              
              {/* Tab: API */}
              {activeTab === 'api' && (
                <div className="space-y-6">
                  <div>
                    <h2 className="text-2xl font-bold text-white mb-2">Clés API</h2>
                    <p className="text-gray-400">Connectez votre bot à Chariow et Groq</p>
                  </div>
                  
                  <div className="bg-yellow-500/10 border border-yellow-500/30 rounded-lg p-4 mb-6">
                    <p className="text-yellow-300 text-sm">
                      ⚠️ <strong>Important :</strong> Ne partagez jamais vos clés API. Elles sont stockées localement et de manière sécurisée.
                    </p>
                  </div>
                  
                  <div>
                    <label className="block text-gray-300 text-sm font-medium mb-2">
                      Clé API Chariow
                    </label>
                    <input
                      type="password"
                      value={formData.chariowApiKey}
                      onChange={(e) => handleChange('chariowApiKey', e.target.value)}
                      className="w-full bg-slate-700/50 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-purple-500 font-mono"
                      placeholder="sk_xxxxxxxx_xxxxxxxxxxxxxxxxxxxxxxxx"
                    />
                    <p className="text-gray-500 text-sm mt-2">
                      Trouvez votre clé API dans les paramètres de votre compte Chariow
                    </p>
                  </div>
                  
                  <div>
                    <label className="block text-gray-300 text-sm font-medium mb-2">
                      Clé API Groq (IA)
                    </label>
                    <input
                      type="password"
                      value={formData.groqApiKey}
                      onChange={(e) => handleChange('groqApiKey', e.target.value)}
                      className="w-full bg-slate-700/50 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-purple-500 font-mono"
                      placeholder="gsk_xxxxxxxxxxxxxxxxxxxxxxxx"
                    />
                    <p className="text-gray-500 text-sm mt-2">
                      Créez une clé gratuite sur <a href="https://console.groq.com" target="_blank" className="text-purple-400 hover:underline">console.groq.com</a>
                    </p>
                  </div>
                  
                  <div>
                    <label className="block text-gray-300 text-sm font-medium mb-2">
                      URL Webhook n8n
                    </label>
                    <input
                      type="url"
                      value={formData.webhookUrl}
                      onChange={(e) => handleChange('webhookUrl', e.target.value)}
                      className="w-full bg-slate-700/50 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-purple-500 font-mono"
                      placeholder="https://votre-instance.app.n8n.cloud/webhook/support-chat"
                    />
                    <p className="text-gray-500 text-sm mt-2">
                      L'URL de votre workflow n8n configuré
                    </p>
                  </div>
                </div>
              )}
              
              {/* Tab: Apparence */}
              {activeTab === 'appearance' && (
                <div className="space-y-6">
                  <div>
                    <h2 className="text-2xl font-bold text-white mb-2">Apparence</h2>
                    <p className="text-gray-400">Personnalisez le look de votre widget</p>
                  </div>
                  
                  <div>
                    <label className="block text-gray-300 text-sm font-medium mb-2">
                      Couleur principale
                    </label>
                    <div className="flex items-center gap-4">
                      <input
                        type="color"
                        value={formData.primaryColor}
                        onChange={(e) => handleChange('primaryColor', e.target.value)}
                        className="w-16 h-16 rounded-lg cursor-pointer border-2 border-white/20"
                      />
                      <input
                        type="text"
                        value={formData.primaryColor}
                        onChange={(e) => handleChange('primaryColor', e.target.value)}
                        className="bg-slate-700/50 border border-white/10 rounded-lg px-4 py-3 text-white font-mono w-32"
                      />
                    </div>
                  </div>
                  
                  <div>
                    <label className="block text-gray-300 text-sm font-medium mb-4">
                      Couleurs prédéfinies
                    </label>
                    <div className="flex gap-3 flex-wrap">
                      {['#9333ea', '#ec4899', '#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4'].map(color => (
                        <button
                          key={color}
                          onClick={() => handleChange('primaryColor', color)}
                          className={`w-10 h-10 rounded-full transition transform hover:scale-110 ${
                            formData.primaryColor === color ? 'ring-2 ring-white ring-offset-2 ring-offset-slate-800' : ''
                          }`}
                          style={{ backgroundColor: color }}
                        />
                      ))}
                    </div>
                  </div>
                  
                  {/* Prévisualisation mini */}
                  <div className="mt-8 p-6 bg-slate-700/30 rounded-xl">
                    <h3 className="text-white font-medium mb-4">Aperçu du bouton</h3>
                    <div className="flex justify-end">
                      <button
                        className="w-14 h-14 rounded-full shadow-lg flex items-center justify-center text-white text-2xl"
                        style={{ backgroundColor: formData.primaryColor }}
                      >
                        💬
                      </button>
                    </div>
                  </div>
                </div>
              )}
              
              {/* Tab: Intégration */}
              {activeTab === 'integration' && (
                <div className="space-y-6">
                  <div>
                    <h2 className="text-2xl font-bold text-white mb-2">Intégration</h2>
                    <p className="text-gray-400">Ajoutez le widget à votre site web</p>
                  </div>
                  
                  <div>
                    <label className="block text-gray-300 text-sm font-medium mb-2">
                      Code à intégrer
                    </label>
                    <div className="relative">
                      <pre className="bg-slate-900 border border-white/10 rounded-lg p-4 text-sm text-gray-300 overflow-x-auto">
                        {generateWidgetCode()}
                      </pre>
                      <button
                        onClick={() => {
                          navigator.clipboard.writeText(generateWidgetCode())
                          alert('Code copié !')
                        }}
                        className="absolute top-2 right-2 bg-purple-600 hover:bg-purple-700 text-white px-3 py-1 rounded text-sm"
                      >
                        📋 Copier
                      </button>
                    </div>
                    <p className="text-gray-500 text-sm mt-2">
                      Collez ce code juste avant la balise &lt;/body&gt; de votre site
                    </p>
                  </div>
                  
                  <div className="bg-blue-500/10 border border-blue-500/30 rounded-lg p-4">
                    <h4 className="text-blue-300 font-medium mb-2">📚 Guide d'installation</h4>
                    <ol className="text-blue-200 text-sm space-y-2 list-decimal list-inside">
                      <li>Configurez vos clés API dans l'onglet "Clés API"</li>
                      <li>Importez le workflow n8n et activez-le</li>
                      <li>Copiez le code ci-dessus</li>
                      <li>Intégrez-le sur votre site ou page de vente Chariow</li>
                    </ol>
                  </div>
                  
                  <div>
                    <h3 className="text-white font-medium mb-4">Télécharger le workflow n8n</h3>
                    <a
                      href="/chariow-support-bot-workflow.json"
                      download
                      className="inline-flex items-center gap-2 bg-slate-700 hover:bg-slate-600 text-white px-6 py-3 rounded-lg transition"
                    >
                      📥 Télécharger le workflow
                    </a>
                  </div>
                </div>
              )}
              
              {/* Bouton sauvegarder */}
              <div className="mt-8 pt-6 border-t border-white/10 flex items-center justify-between">
                <div>
                  {saved && (
                    <span className="text-green-400 flex items-center gap-2">
                      ✅ Modifications sauvegardées
                    </span>
                  )}
                </div>
                <button
                  onClick={handleSave}
                  className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white px-8 py-3 rounded-lg font-semibold transition"
                >
                  💾 Sauvegarder
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      {/* Widget Preview */}
      {showPreview && (
        <ChatWidget 
          onClose={() => setShowPreview(false)} 
          config={formData}
        />
      )}
    </div>
  )
}

export default DashboardPage
