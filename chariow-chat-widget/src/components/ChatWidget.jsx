import { useState, useRef, useEffect } from 'react'
import { MessageCircle, X, Send, Loader2, User, Bot, ShieldCheck, KeyRound } from 'lucide-react'

// Configuration par défaut
const DEFAULT_CONFIG = {
  webhookUrl: 'http://localhost:8080/webhook/support-chat',
  botName: 'Assistant',
  shopName: 'la boutique',
  primaryColor: '#9333ea',
  welcomeMessage: 'Bonjour ! 👋 Je suis votre assistant support. Comment puis-je vous aider aujourd\'hui ?'
}

// Fonction pour convertir le texte avec des liens markdown en JSX
const parseMessageText = (text) => {
  if (!text) return null
  
  // Regex pour détecter les liens markdown: [texte](url)
  const markdownLinkRegex = /\[([^\]]+)\]\(([^)]+)\)/g
  const parts = []
  let lastIndex = 0
  let match
  
  while ((match = markdownLinkRegex.exec(text)) !== null) {
    // Ajouter le texte avant le lien
    if (match.index > lastIndex) {
      parts.push(text.substring(lastIndex, match.index))
    }
    
    // Ajouter le lien cliquable
    const linkText = match[1]
    const linkUrl = match[2]
    parts.push(
      <a
        key={match.index}
        href={linkUrl}
        target="_blank"
        rel="noopener noreferrer"
        className="text-blue-600 hover:text-blue-800 underline font-medium"
      >
        {linkText}
      </a>
    )
    
    lastIndex = markdownLinkRegex.lastIndex
  }
  
  // Ajouter le texte restant
  if (lastIndex < text.length) {
    parts.push(text.substring(lastIndex))
  }
  
  return parts.length > 0 ? parts : text
}

export default function ChatWidget({ onClose, startOpen = false, config = {} }) {
  // Fusionner la config par défaut avec celle fournie
  const finalConfig = { ...DEFAULT_CONFIG, ...config }
  
  const [isOpen, setIsOpen] = useState(startOpen || !!onClose)
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'bot',
      text: finalConfig.welcomeMessage,
      timestamp: new Date()
    }
  ])
  const [inputMessage, setInputMessage] = useState('')
  const [email, setEmail] = useState('')
  const [isEmailSet, setIsEmailSet] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [sessionToken, setSessionToken] = useState(() => {
    // Récupérer le token de session stocké si existe
    return sessionStorage.getItem('support_session_token') || ''
  })
  const [awaitingOtp, setAwaitingOtp] = useState(false)
  const [otpCode, setOtpCode] = useState('')
  const [pendingMessage, setPendingMessage] = useState('')
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)
  const otpInputRef = useRef(null)

  // Auto-scroll vers le bas
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  useEffect(() => {
    if (isOpen && inputRef.current && !awaitingOtp) {
      inputRef.current.focus()
    }
    if (awaitingOtp && otpInputRef.current) {
      otpInputRef.current.focus()
    }
  }, [isOpen, awaitingOtp])

  // Sauvegarder le token de session
  useEffect(() => {
    if (sessionToken) {
      sessionStorage.setItem('support_session_token', sessionToken)
    }
  }, [sessionToken])

  const handleToggle = () => {
    if (isOpen && onClose) {
      onClose()
    } else {
      setIsOpen(!isOpen)
    }
  }

  const handleEmailSubmit = (e) => {
    e.preventDefault()
    if (email.trim() && email.includes('@')) {
      setIsEmailSet(true)
      setMessages(prev => [...prev, {
        id: Date.now(),
        type: 'bot',
        text: `Parfait ${email} ! Quelle est votre question ?`,
        timestamp: new Date()
      }])
    }
  }

  // Gérer la soumission du code OTP
  const handleOtpSubmit = async (e) => {
    e.preventDefault()
    if (otpCode.length !== 6 || isLoading) return

    setIsLoading(true)
    
    // Afficher le code saisi dans le chat
    setMessages(prev => [...prev, {
      id: Date.now(),
      type: 'user',
      text: `Code de vérification: ${otpCode}`,
      timestamp: new Date()
    }])

    try {
      const response = await fetch(finalConfig.webhookUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: email,
          message: pendingMessage,
          otp_code: otpCode,
          session_token: sessionToken,
          conversation_id: `conv_${Date.now()}`
        })
      })

      const data = await response.json()
      console.log('Réponse OTP:', JSON.stringify(data, null, 2))

      // Sauvegarder le nouveau token de session si fourni
      if (data.session_token) {
        setSessionToken(data.session_token)
      }

      // Réinitialiser le mode OTP
      setAwaitingOtp(false)
      setOtpCode('')
      setPendingMessage('')

      // Traiter la réponse
      if (data.status === 'otp_error') {
        setMessages(prev => [...prev, {
          id: Date.now() + 1,
          type: 'bot',
          text: data.message,
          timestamp: new Date(),
          isOtpError: true
        }])
        // Si c'était une erreur temporaire, rester en mode OTP
        if (data.message && !data.message.includes('invalidé') && !data.message.includes('refaire')) {
          setAwaitingOtp(true)
          setPendingMessage(pendingMessage)
        }
      } else {
        // Succès - afficher la réponse
        let messageText = data.message || data.response || 'Réponse reçue'
        setMessages(prev => [...prev, {
          id: Date.now() + 1,
          type: 'bot',
          text: messageText,
          timestamp: new Date(),
          metadata: data.metadata,
          isVerified: data.metadata?.identity_verified
        }])
      }

    } catch (error) {
      console.error('Erreur OTP:', error)
      setMessages(prev => [...prev, {
        id: Date.now() + 1,
        type: 'bot',
        text: `Erreur: ${error.message}`,
        timestamp: new Date()
      }])
      setAwaitingOtp(false)
    } finally {
      setIsLoading(false)
    }
  }

  const handleSendMessage = async (e) => {
    e.preventDefault()
    
    if (!inputMessage.trim() || isLoading) return

    const userMessage = {
      id: Date.now(),
      type: 'user',
      text: inputMessage,
      timestamp: new Date()
    }

    setMessages(prev => [...prev, userMessage])
    const currentMessage = inputMessage
    setInputMessage('')
    setIsLoading(true)

    try {
      const response = await fetch(finalConfig.webhookUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: email,
          message: currentMessage,
          session_token: sessionToken,
          conversation_id: `conv_${Date.now()}`
        })
      })

      const data = await response.json()
      console.log('Réponse complète du bot:', JSON.stringify(data, null, 2))

      // Sauvegarder le nouveau token de session si fourni
      if (data.session_token) {
        setSessionToken(data.session_token)
      }

      // Gestion du flux OTP
      if (data.status === 'otp_required') {
        setAwaitingOtp(true)
        setPendingMessage(currentMessage)
        setMessages(prev => [...prev, {
          id: Date.now() + 1,
          type: 'bot',
          text: data.message,
          timestamp: new Date(),
          isOtpRequest: true
        }])
        return
      }

      if (data.status === 'otp_error') {
        setMessages(prev => [...prev, {
          id: Date.now() + 1,
          type: 'bot',
          text: data.message,
          timestamp: new Date(),
          isOtpError: true
        }])
        return
      }

      // Gérer différents formats de réponse possibles
      let messageText = data.message 
        || data.response 
        || data.content 
        || data.text
        || (typeof data === 'string' ? data : null)
      
      if (!messageText && data.choices && data.choices[0]) {
        messageText = data.choices[0].message?.content || data.choices[0].text
      }

      console.log('Message extrait:', messageText)  // Debug

      const botMessage = {
        id: Date.now() + 1,
        type: 'bot',
        text: messageText || `Réponse reçue mais format inattendu. Données: ${JSON.stringify(data).substring(0, 200)}`,
        timestamp: new Date(),
        metadata: data.metadata
      }

      setMessages(prev => [...prev, botMessage])

    } catch (error) {
      console.error('Erreur complète:', error)
      setMessages(prev => [...prev, {
        id: Date.now() + 1,
        type: 'bot',
        text: `Erreur de connexion: ${error.message}. Vérifiez la console pour plus de détails.`,
        timestamp: new Date()
      }])
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <>
      {/* Bouton flottant */}
      <button
        onClick={handleToggle}
        className={`fixed bottom-6 right-6 z-50 rounded-full p-4 shadow-2xl transition-all duration-300 hover:scale-110 ${
          isOpen 
            ? 'bg-gray-800 hover:bg-gray-700' 
            : 'animate-bounce-slow'
        }`}
        style={!isOpen ? { backgroundColor: finalConfig.primaryColor } : {}}
        aria-label={isOpen ? 'Fermer le chat' : 'Ouvrir le chat'}
      >
        {isOpen ? (
          <X className="w-6 h-6 text-white" />
        ) : (
          <MessageCircle className="w-6 h-6 text-white" />
        )}
        {!isOpen && (
          <span className="absolute -top-1 -right-1 flex h-3 w-3">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-pink-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-3 w-3 bg-pink-500"></span>
          </span>
        )}
      </button>

      {/* Fenêtre de chat */}
      {isOpen && (
        <div className="fixed bottom-24 right-6 z-50 w-96 max-w-[calc(100vw-3rem)] animate-slide-up">
          <div className="bg-white rounded-2xl shadow-2xl flex flex-col h-[600px] max-h-[80vh] overflow-hidden">
            
            {/* Header */}
            <div 
              className="px-6 py-4 flex items-center justify-between"
              style={{ background: `linear-gradient(to right, ${finalConfig.primaryColor}, ${finalConfig.primaryColor}dd)` }}
            >
              <div className="flex items-center space-x-3">
                <div className="relative">
                  <div className="w-10 h-10 bg-white rounded-full flex items-center justify-center">
                    <Bot className="w-6 h-6" style={{ color: finalConfig.primaryColor }} />
                  </div>
                  <span className="absolute bottom-0 right-0 w-3 h-3 bg-green-400 border-2 border-white rounded-full"></span>
                </div>
                <div>
                  <h3 className="text-white font-semibold">{finalConfig.botName} - {finalConfig.shopName}</h3>
                  <p className="text-white/70 text-xs">En ligne • Répond instantanément</p>
                </div>
              </div>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50 scrollbar-hide">
              {messages.map((message) => (
                <div
                  key={message.id}
                  className={`flex items-start space-x-2 animate-fade-in ${
                    message.type === 'user' ? 'flex-row-reverse space-x-reverse' : ''
                  }`}
                >
                  <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                    message.type === 'user' 
                      ? 'bg-gradient-to-r from-indigo-600 to-purple-600' 
                      : message.isOtpRequest 
                        ? 'bg-amber-100 border-2 border-amber-400'
                        : message.isVerified
                          ? 'bg-green-100 border-2 border-green-400'
                          : 'bg-white border-2 border-gray-200'
                  }`}>
                    {message.type === 'user' ? (
                      <User className="w-4 h-4 text-white" />
                    ) : message.isOtpRequest ? (
                      <KeyRound className="w-4 h-4 text-amber-600" />
                    ) : message.isVerified ? (
                      <ShieldCheck className="w-4 h-4 text-green-600" />
                    ) : (
                      <Bot className="w-4 h-4 text-indigo-600" />
                    )}
                  </div>
                  <div className={`flex-1 ${message.type === 'user' ? 'text-right' : ''}`}>
                    <div className={`inline-block max-w-[80%] rounded-2xl px-4 py-2 ${
                      message.type === 'user'
                        ? 'bg-gradient-to-r from-indigo-600 to-purple-600 text-white'
                        : message.isOtpRequest
                          ? 'bg-amber-50 border border-amber-200 text-gray-800'
                          : message.isVerified
                            ? 'bg-green-50 border border-green-200 text-gray-800'
                            : 'bg-white text-gray-800 shadow-sm'
                    }`}>
                      <div className="text-sm whitespace-pre-wrap break-words">
                        {parseMessageText(message.text)}
                      </div>
                      {message.isVerified && (
                        <div className="flex items-center gap-1 mt-2 text-xs text-green-600">
                          <ShieldCheck className="w-3 h-3" />
                          <span>Identité vérifiée</span>
                        </div>
                      )}
                    </div>
                    <p className="text-xs text-gray-400 mt-1">
                      {message.timestamp.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })}
                    </p>
                  </div>
                </div>
              ))}
              
              {isLoading && (
                <div className="flex items-center space-x-2 animate-fade-in">
                  <div className="w-8 h-8 rounded-full bg-white border-2 border-gray-200 flex items-center justify-center">
                    <Bot className="w-4 h-4 text-indigo-600" />
                  </div>
                  <div className="bg-white rounded-2xl px-4 py-3 shadow-sm">
                    <div className="flex space-x-1">
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                    </div>
                  </div>
                </div>
              )}
              
              <div ref={messagesEndRef} />
            </div>

            {/* Input */}
            <div className="p-4 bg-white border-t border-gray-200">
              {!isEmailSet ? (
                <form onSubmit={handleEmailSubmit} className="space-y-2">
                  <label className="block text-sm font-medium text-gray-700">
                    Votre email pour continuer :
                  </label>
                  <div className="flex space-x-2">
                    <input
                      ref={inputRef}
                      type="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder="exemple@email.com"
                      className="flex-1 px-4 py-2 border border-gray-300 rounded-full focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                      required
                    />
                    <button
                      type="submit"
                      className="px-6 py-2 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-full hover:from-indigo-700 hover:to-purple-700 transition-all font-medium"
                    >
                      OK
                    </button>
                  </div>
                </form>
              ) : awaitingOtp ? (
                <form onSubmit={handleOtpSubmit} className="space-y-3">
                  <div className="flex items-center gap-2 text-amber-600 text-sm">
                    <KeyRound className="w-4 h-4" />
                    <span className="font-medium">Entrez le code reçu par email</span>
                  </div>
                  <div className="flex space-x-2">
                    <input
                      ref={otpInputRef}
                      type="text"
                      inputMode="numeric"
                      pattern="[0-9]*"
                      maxLength={6}
                      value={otpCode}
                      onChange={(e) => setOtpCode(e.target.value.replace(/\D/g, '').slice(0, 6))}
                      placeholder="• • • • • •"
                      className="flex-1 px-4 py-3 text-center text-2xl font-mono tracking-[0.5em] border border-amber-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-amber-500 focus:border-transparent bg-amber-50"
                      disabled={isLoading}
                    />
                    <button
                      type="submit"
                      disabled={isLoading || otpCode.length !== 6}
                      className="px-6 py-3 bg-gradient-to-r from-amber-500 to-orange-500 text-white rounded-xl hover:from-amber-600 hover:to-orange-600 transition-all disabled:opacity-50 disabled:cursor-not-allowed font-medium"
                    >
                      {isLoading ? (
                        <Loader2 className="w-5 h-5 animate-spin" />
                      ) : (
                        'Valider'
                      )}
                    </button>
                  </div>
                  <button
                    type="button"
                    onClick={() => {
                      setAwaitingOtp(false)
                      setPendingMessage('')
                      setOtpCode('')
                    }}
                    className="w-full text-sm text-gray-500 hover:text-gray-700 transition"
                  >
                    Annuler la vérification
                  </button>
                </form>
              ) : (
                <form onSubmit={handleSendMessage} className="flex items-center space-x-2">
                  <input
                    ref={inputRef}
                    type="text"
                    value={inputMessage}
                    onChange={(e) => setInputMessage(e.target.value)}
                    placeholder="Écrivez votre message..."
                    className="flex-1 px-4 py-3 border border-gray-300 rounded-full focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                    disabled={isLoading}
                  />
                  <button
                    type="submit"
                    disabled={isLoading || !inputMessage.trim()}
                    className="p-3 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-full hover:from-indigo-700 hover:to-purple-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {isLoading ? (
                      <Loader2 className="w-5 h-5 animate-spin" />
                    ) : (
                      <Send className="w-5 h-5" />
                    )}
                  </button>
                </form>
              )}
              {/* Indicateur de session sécurisée */}
              {sessionToken && isEmailSet && !awaitingOtp && (
                <div className="flex items-center justify-center gap-1 mt-2 text-xs text-green-600">
                  <ShieldCheck className="w-3 h-3" />
                  <span>Session sécurisée</span>
                </div>
              )}
            </div>

            {/* Footer */}
            <div className="px-4 py-2 bg-gray-50 border-t border-gray-200">
              <p className="text-xs text-center text-gray-500">
                Propulsé par <span className="font-semibold text-indigo-600">Maurice CODJO</span>
              </p>
            </div>
          </div>
        </div>
      )}
    </>
  )
}
