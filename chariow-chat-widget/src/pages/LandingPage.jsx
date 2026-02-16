import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import ChatWidget from '../components/ChatWidget'

const LandingPage = () => {
  const [showWidget, setShowWidget] = useState(false)
  const { isAuthenticated, user } = useAuthStore()

  const features = [
    {
      icon: '💬',
      title: 'Support Instantané',
      description: 'Votre assistant répond à vos clients 24h/24, 7j/7 sans temps d\'attente.'
    },
    {
      icon: '🎯',
      title: 'Personnalisé',
      description: 'Chaque client est appelé par son prénom avec son historique d\'achats dans votre boutique.'
    },
    {
      icon: '🛍️',
      title: 'Ventes Intégrées',
      description: 'Recommande VOS produits avec liens d\'achat directs pour booster vos ventes.'
    },
    {
      icon: '🔑',
      title: 'Gestion des Licences',
      description: 'Fournit instantanément les clés de licence et liens d\'accès de vos produits.'
    },
    {
      icon: '🤝',
      title: 'Escalade Intelligente',
      description: 'Transfère automatiquement les cas complexes vers vous ou votre équipe.'
    },
    {
      icon: '💰',
      title: 'Économisez sur le Support',
      description: 'Réduisez vos coûts de support client jusqu\'à 80% grâce à l\'automatisation IA.'
    }
  ]

  const howItWorks = [
    {
      step: '01',
      title: 'Le client pose sa question',
      description: 'Via le widget de chat intégré sur votre site'
    },
    {
      step: '02',
      title: 'Aria analyse le contexte',
      description: 'Récupère automatiquement les données client depuis Chariow'
    },
    {
      step: '03',
      title: 'Réponse personnalisée',
      description: 'Aria répond avec empathie en utilisant le prénom du client'
    },
    {
      step: '04',
      title: 'Action ou escalade',
      description: 'Résout le problème ou transfère à un humain si nécessaire'
    }
  ]

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 bg-slate-900/80 backdrop-blur-lg border-b border-white/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-2">
              <span className="text-2xl">🤖</span>
              <span className="text-xl font-bold text-white">Support Bot</span>
              <span className="text-sm text-purple-400">pour vendeurs Chariow</span>
            </div>
            <div className="hidden md:flex items-center gap-8">
              <a href="#features" className="text-gray-300 hover:text-white transition">Fonctionnalités</a>
              <a href="#how-it-works" className="text-gray-300 hover:text-white transition">Comment ça marche</a>
              <a href="#demo" className="text-gray-300 hover:text-white transition">Démo</a>
            </div>
            <div className="flex items-center gap-3">
              {isAuthenticated ? (
                <Link 
                  to="/dashboard"
                  className="bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded-lg font-medium transition"
                >
                  📊 Dashboard
                </Link>
              ) : (
                <>
                  <Link 
                    to="/login"
                    className="text-gray-300 hover:text-white transition px-4 py-2"
                  >
                    Connexion
                  </Link>
                  <Link 
                    to="/register"
                    className="bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded-lg font-medium transition"
                  >
                    Créer mon bot
                  </Link>
                </>
              )}
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <div>
              <div className="inline-flex items-center gap-2 bg-purple-500/20 border border-purple-500/30 rounded-full px-4 py-2 mb-6">
                <span className="animate-pulse w-2 h-2 bg-green-400 rounded-full"></span>
                <span className="text-purple-300 text-sm">Propulsé par l'IA</span>
              </div>
              <h1 className="text-4xl md:text-6xl font-bold text-white mb-6 leading-tight">
                L'assistant IA qui
                <span className="text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-400"> gère votre support </span>
                à votre place
              </h1>
              <p className="text-xl text-gray-300 mb-8">
                Vendeur sur Chariow ? Automatisez votre support client avec un assistant IA personnalisé. 
                Il connaît vos produits, vos clients et répond 24/7 à leur place.
              </p>
              <div className="flex flex-col sm:flex-row gap-4">
                <Link 
                  to="/register"
                  className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white px-8 py-4 rounded-xl font-semibold text-lg transition transform hover:scale-105 shadow-lg shadow-purple-500/25 text-center"
                >
                  🚀 Créer mon bot gratuit
                </Link>
                <button 
                  onClick={() => setShowWidget(true)}
                  className="border border-white/20 hover:bg-white/10 text-white px-8 py-4 rounded-xl font-semibold text-lg transition text-center"
                >
                  💬 Voir une démo
                </button>
              </div>
              <div className="mt-10 flex items-center gap-8">
                <div>
                  <p className="text-3xl font-bold text-white">-80%</p>
                  <p className="text-gray-400 text-sm">Coûts support</p>
                </div>
                <div className="w-px h-12 bg-white/20"></div>
                <div>
                  <p className="text-3xl font-bold text-white">24/7</p>
                  <p className="text-gray-400 text-sm">Disponibilité</p>
                </div>
                <div className="w-px h-12 bg-white/20"></div>
                <div>
                  <p className="text-3xl font-bold text-white">&lt;2s</p>
                  <p className="text-gray-400 text-sm">Réponse</p>
                </div>
              </div>
            </div>
            <div className="relative">
              <div className="absolute inset-0 bg-gradient-to-r from-purple-500 to-pink-500 rounded-3xl blur-3xl opacity-20"></div>
              <div className="relative bg-slate-800/50 backdrop-blur-xl border border-white/10 rounded-3xl p-6 shadow-2xl">
                <div className="flex items-center gap-3 mb-4 pb-4 border-b border-white/10">
                  <div className="w-10 h-10 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full flex items-center justify-center text-white font-bold">🤖</div>
                  <div>
                    <p className="text-white font-semibold">Assistant Support</p>
                    <p className="text-green-400 text-sm flex items-center gap-1">
                      <span className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></span>
                      En ligne
                    </p>
                  </div>
                </div>
                <div className="space-y-4">
                  <div className="flex justify-end">
                    <div className="bg-purple-600 text-white px-4 py-2 rounded-2xl rounded-tr-sm max-w-xs">
                      Bonjour, j'ai acheté un produit mais je n'arrive pas à y accéder
                    </div>
                  </div>
                  <div className="flex justify-start">
                    <div className="bg-slate-700 text-white px-4 py-3 rounded-2xl rounded-tl-sm max-w-sm">
                      <p>Bonjour Maurice ! 👋</p>
                      <p className="mt-2">Je vois que tu as acheté <strong>"Pack Templates Notion"</strong> le 10 février.</p>
                      <p className="mt-2">Voici ton lien d'accès :</p>
                      <a href="#" className="text-purple-400 hover:underline block mt-1">📦 Télécharger le pack →</a>
                    </div>
                  </div>
                  <div className="flex justify-end">
                    <div className="bg-purple-600 text-white px-4 py-2 rounded-2xl rounded-tr-sm">
                      Super merci ! 🙏
                    </div>
                  </div>
                  <div className="flex justify-start">
                    <div className="bg-slate-700 text-white px-4 py-3 rounded-2xl rounded-tl-sm">
                      <p>Avec plaisir ! 💜</p>
                      <p className="mt-1 text-gray-300 text-sm">N'hésite pas si tu as d'autres questions !</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-20 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
              Tout ce dont votre boutique a besoin
            </h2>
            <p className="text-xl text-gray-400 max-w-2xl mx-auto">
              Connecté à l'API Chariow, votre bot accède aux données de vos clients pour un support ultra-personnalisé
            </p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feature, index) => (
              <div 
                key={index}
                className="bg-slate-800/50 backdrop-blur border border-white/10 rounded-2xl p-6 hover:border-purple-500/50 transition group"
              >
                <div className="text-4xl mb-4 group-hover:scale-110 transition">{feature.icon}</div>
                <h3 className="text-xl font-semibold text-white mb-2">{feature.title}</h3>
                <p className="text-gray-400">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How it Works */}
      <section id="how-it-works" className="py-20 px-4 bg-slate-900/50">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
              Comment ça marche ?
            </h2>
            <p className="text-xl text-gray-400">
              Un processus simple et efficace
            </p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
            {howItWorks.map((item, index) => (
              <div key={index} className="relative">
                {index < howItWorks.length - 1 && (
                  <div className="hidden lg:block absolute top-8 left-full w-full h-0.5 bg-gradient-to-r from-purple-500 to-transparent"></div>
                )}
                <div className="bg-gradient-to-br from-purple-500 to-pink-500 w-16 h-16 rounded-2xl flex items-center justify-center text-white font-bold text-xl mb-4">
                  {item.step}
                </div>
                <h3 className="text-xl font-semibold text-white mb-2">{item.title}</h3>
                <p className="text-gray-400">{item.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Demo Section */}
      <section id="demo" className="py-20 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <div className="bg-gradient-to-r from-purple-900/50 to-pink-900/50 backdrop-blur border border-purple-500/30 rounded-3xl p-12">
            <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
              Prêt à automatiser votre support client ?
            </h2>
            <p className="text-xl text-gray-300 mb-8">
              Créez votre bot personnalisé en moins de 5 minutes
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link 
                to="/register"
                className="bg-white hover:bg-gray-100 text-purple-900 px-8 py-4 rounded-xl font-semibold text-lg transition transform hover:scale-105 shadow-xl"
              >
                🚀 Commencer gratuitement
              </Link>
              <button 
                onClick={() => setShowWidget(true)}
                className="border border-white/30 hover:bg-white/10 text-white px-8 py-4 rounded-xl font-semibold text-lg transition"
              >
                💬 Voir la démo
              </button>
            </div>
            <p className="text-gray-400 text-sm mt-4">
              Aucune carte bancaire requise • Configuration en 5 min
            </p>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-white/10 py-12 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-2">
              <span className="text-2xl">🤖</span>
              <span className="text-xl font-bold text-white">Support Bot</span>
              <span className="text-sm text-purple-400">pour vendeurs Chariow</span>
            </div>
            <p className="text-gray-400">
              © 2026 Propulsé par Chariow MCP API
            </p>
            <div className="flex items-center gap-6">
              <a href="#" className="text-gray-400 hover:text-white transition">Confidentialité</a>
              <a href="#" className="text-gray-400 hover:text-white transition">CGU</a>
              <a href="mailto:support@chariow.com" className="text-gray-400 hover:text-white transition">Contact</a>
            </div>
          </div>
        </div>
      </footer>

      {/* Chat Widget */}
      {showWidget && <ChatWidget onClose={() => setShowWidget(false)} />}
    </div>
  )
}

export default LandingPage
