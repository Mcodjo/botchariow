import { useState, useEffect, useRef } from 'react'
import { 
  LayoutDashboard, Activity, AlertCircle, CheckCircle2, Clock, Mail, MessageSquare, 
  User, Users, X, TrendingUp, TrendingDown, Zap, Database, Globe, Settings, History,
  Bell, RefreshCw, Search, ChevronRight, ChevronLeft, LogOut, Store, Key, Save, Eye, 
  EyeOff, Copy, Check, AlertTriangle, Server, Cpu, HardDrive, Wifi, WifiOff, Archive,
  Bot, Sparkles, Shield, Link, Unlink, Calendar, Filter, ExternalLink
} from 'lucide-react'

const AdminPanel = () => {
  // State
  const [activeSection, setActiveSection] = useState('dashboard')
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [connected, setConnected] = useState(false)
  const [pendingTransfers, setPendingTransfers] = useState([])
  const [transferHistory, setTransferHistory] = useState([])
  const [selectedTransfer, setSelectedTransfer] = useState(null)
  const [showModal, setShowModal] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  
  const wsRef = useRef(null)
  const audioRef = useRef(null)

  // Stats
  const [stats, setStats] = useState({
    totalCustomers: 0,
    activeConversations: 0,
    pendingTransfers: 0,
    resolvedToday: 0,
    avgResponseTime: '2.1s',
    satisfactionRate: 94.5,
    otpSentToday: 0
  })

  // Bot Health
  const [botHealth, setBotHealth] = useState({
    status: 'healthy',
    uptime: '5d 14h 32m',
    cpuUsage: 12,
    memoryUsage: 35,
    apiLatency: 145,
    version: '2.0.0'
  })

  // Services
  const [services] = useState([
    { name: 'Chariow API', status: 'online', latency: '145ms', icon: Store },
    { name: 'Groq AI', status: 'online', latency: '89ms', icon: Bot },
    { name: 'SMTP', status: 'online', latency: '52ms', icon: Mail },
    { name: 'WebSocket', status: 'online', latency: '12ms', icon: Wifi }
  ])

  // Config
  const [config, setConfig] = useState({
    shopName: 'Chariow',
    apiKey: '',
    apiKeyVisible: false,
    supportEmail: 'support@chariow.com',
    webhookUrl: '',
    enableNotifications: true,
    enableSoundAlerts: true,
    autoTransferDelay: 30,
    workingHoursStart: '09:00',
    workingHoursEnd: '18:00',
    language: 'fr'
  })
  const [configSaved, setConfigSaved] = useState(false)
  const [copiedKey, setCopiedKey] = useState(false)

  // Effects
  useEffect(() => {
    connectWebSocket()
    loadStats()
    loadConfig()
    
    audioRef.current = new Audio('data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhBjKM0++5aRsFKHzM8OZXGP')
    if (audioRef.current) audioRef.current.volume = 0.3

    const interval = setInterval(loadStats, 30000)
    return () => {
      if (wsRef.current) wsRef.current.close()
      clearInterval(interval)
    }
  }, [])

  const connectWebSocket = () => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const ws = new WebSocket(`${protocol}//${window.location.host}/admin/ws`)
    
    ws.onopen = () => setConnected(true)
    ws.onclose = () => { setConnected(false); setTimeout(connectWebSocket, 5000) }
    ws.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data)
        if (data.type === 'transfer' || data.type === 'new_transfer') {
          const transfer = data.transfer || data.data
          const newTransfer = { ...transfer, id: transfer.id || Date.now(), status: 'pending', isNew: true, timestamp: transfer.timestamp || new Date().toISOString() }
          setPendingTransfers(prev => [newTransfer, ...prev])
          setStats(prev => ({ ...prev, pendingTransfers: prev.pendingTransfers + 1 }))
          
          if (config.enableNotifications && Notification.permission === 'granted') {
            new Notification('🔔 Nouveau transfert', { body: `${transfer.customer_name} - ${transfer.reason}` })
          }
          if (config.enableSoundAlerts && audioRef.current) audioRef.current.play().catch(() => {})
          
          setTimeout(() => setPendingTransfers(prev => prev.map(t => t.id === newTransfer.id ? { ...t, isNew: false } : t)), 3000)
        }
        if (data.type === 'initial_data') {
          setPendingTransfers(data.pending_transfers || [])
          setTransferHistory(data.history || [])
        }
      } catch {}
    }
    wsRef.current = ws
  }

  const loadStats = async () => {
    try {
      const [healthResp, statsResp, transfersResp, historyResp] = await Promise.all([
        fetch('/api/health'),
        fetch('/api/stats'),
        fetch('/api/transfers/pending'),
        fetch('/api/transfers/history')
      ])
      
      if (healthResp.ok) {
        const data = await healthResp.json()
        setBotHealth(prev => ({ ...prev, status: data.status || 'healthy' }))
      }
      
      if (statsResp.ok) {
        const data = await statsResp.json()
        if (data.stats) {
          setStats(prev => ({
            ...prev,
            totalCustomers: data.stats.totalCustomers || 0,
            activeConversations: data.stats.activeConversations || 0,
            pendingTransfers: data.stats.pendingTransfers || prev.pendingTransfers,
            resolvedToday: data.stats.resolvedToday || prev.resolvedToday,
            otpSentToday: data.stats.otpSentToday || 0
          }))
        }
      }
      
      if (transfersResp.ok) {
        const data = await transfersResp.json()
        if (data.transfers) {
          setPendingTransfers(data.transfers)
        }
      }
      
      if (historyResp.ok) {
        const data = await historyResp.json()
        if (data.history) {
          setTransferHistory(data.history)
        }
      }
    } catch {}
  }

  const loadConfig = async () => {
    // Charger depuis localStorage d'abord
    const saved = localStorage.getItem('botConfig')
    if (saved) { try { setConfig(prev => ({ ...prev, ...JSON.parse(saved) })) } catch {} }
    
    // Puis essayer de charger depuis l'API
    try {
      const resp = await fetch('/api/config')
      if (resp.ok) {
        const data = await resp.json()
        if (data.config && Object.keys(data.config).length > 0) {
          setConfig(prev => ({
            ...prev,
            shopName: data.config.shop_name || prev.shopName,
            supportEmail: data.config.support_email || prev.supportEmail,
            webhookUrl: data.config.webhook_url || prev.webhookUrl,
            autoTransferDelay: parseInt(data.config.auto_transfer_delay) || prev.autoTransferDelay,
            workingHoursStart: data.config.working_hours_start || prev.workingHoursStart,
            workingHoursEnd: data.config.working_hours_end || prev.workingHoursEnd,
            language: data.config.language || prev.language,
            enableNotifications: data.config.enable_notifications === 'true',
            enableSoundAlerts: data.config.enable_sound_alerts === 'true'
          }))
        }
      }
    } catch {}
  }

  const saveConfig = async () => {
    // Sauvegarder localement
    localStorage.setItem('botConfig', JSON.stringify(config))
    
    // Sauvegarder sur le serveur
    try {
      await fetch('/api/config', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          shop_name: config.shopName,
          support_email: config.supportEmail,
          webhook_url: config.webhookUrl,
          auto_transfer_delay: config.autoTransferDelay.toString(),
          working_hours_start: config.workingHoursStart,
          working_hours_end: config.workingHoursEnd,
          language: config.language,
          enable_notifications: config.enableNotifications.toString(),
          enable_sound_alerts: config.enableSoundAlerts.toString()
        })
      })
    } catch {}
    
    setConfigSaved(true)
    setTimeout(() => setConfigSaved(false), 2000)
  }

  const copyApiKey = () => {
    navigator.clipboard.writeText(config.apiKey)
    setCopiedKey(true)
    setTimeout(() => setCopiedKey(false), 2000)
  }

  const handleResolve = async (id) => {
    const transfer = pendingTransfers.find(t => t.id === id)
    if (transfer) {
      // Appeler l'API pour résoudre
      try {
        await fetch(`/api/transfers/${id}/resolve`, { method: 'POST' })
      } catch {}
      
      setTransferHistory(prev => [{ ...transfer, resolvedAt: new Date().toISOString(), status: 'resolved' }, ...prev])
      setPendingTransfers(prev => prev.filter(t => t.id !== id))
      setStats(prev => ({ ...prev, pendingTransfers: Math.max(0, prev.pendingTransfers - 1), resolvedToday: prev.resolvedToday + 1 }))
      setShowModal(false)
    }
  }

  // Navigation items
  const navItems = [
    { id: 'dashboard', label: 'Tableau de bord', icon: LayoutDashboard },
    { id: 'transfers', label: 'Transferts', icon: Bell, badge: stats.pendingTransfers },
    { id: 'config', label: 'Configuration', icon: Settings },
  ]

  // ==================== RENDER DASHBOARD ====================
  const renderDashboard = () => (
    <div className="space-y-6 animate-fade-in">
      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100 hover:shadow-md transition-shadow">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-xl bg-blue-50 flex items-center justify-center text-blue-500">
              <Users size={24} />
            </div>
            <div>
              <p className="text-2xl font-bold text-slate-900">{stats.totalCustomers}</p>
              <p className="text-sm text-slate-500">Clients Total</p>
            </div>
          </div>
          <div className="mt-4 flex items-center gap-1 text-sm text-emerald-600">
            <TrendingUp size={14} /> <span>+12% ce mois</span>
          </div>
        </div>

        <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100 hover:shadow-md transition-shadow">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-xl bg-emerald-50 flex items-center justify-center text-emerald-500">
              <MessageSquare size={24} />
            </div>
            <div>
              <p className="text-2xl font-bold text-slate-900">{stats.activeConversations}</p>
              <p className="text-sm text-slate-500">Conversations Actives</p>
            </div>
          </div>
        </div>

        <div className="bg-gradient-to-br from-amber-50 to-orange-50 rounded-2xl p-6 shadow-sm border border-amber-100 hover:shadow-md transition-shadow relative overflow-hidden">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-xl bg-amber-100 flex items-center justify-center text-amber-600">
              <Bell size={24} />
            </div>
            <div>
              <p className="text-2xl font-bold text-slate-900">{stats.pendingTransfers}</p>
              <p className="text-sm text-slate-600">Transferts en Attente</p>
            </div>
          </div>
          {stats.pendingTransfers > 0 && (
            <div className="absolute top-4 right-4 w-3 h-3 bg-amber-500 rounded-full animate-pulse-dot"></div>
          )}
        </div>

        <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100 hover:shadow-md transition-shadow">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-xl bg-violet-50 flex items-center justify-center text-violet-500">
              <CheckCircle2 size={24} />
            </div>
            <div>
              <p className="text-2xl font-bold text-slate-900">{stats.resolvedToday}</p>
              <p className="text-sm text-slate-500">Résolus Aujourd'hui</p>
            </div>
          </div>
        </div>
      </div>

      {/* Charts & Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Performance */}
        <div className="lg:col-span-2 bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
          <div className="flex items-center justify-between mb-6">
            <h3 className="font-semibold text-slate-900 flex items-center gap-2">
              <Activity size={20} className="text-indigo-500" /> Performance du Bot
            </h3>
            <select className="text-sm border border-slate-200 rounded-lg px-3 py-1.5 bg-slate-50 focus:outline-none focus:ring-2 focus:ring-indigo-500">
              <option>7 derniers jours</option>
              <option>30 derniers jours</option>
            </select>
          </div>
          <div className="space-y-5">
            <div>
              <div className="flex justify-between mb-2">
                <span className="text-sm text-slate-600">Taux de résolution automatique</span>
                <span className="text-sm font-semibold text-slate-900">{stats.satisfactionRate}%</span>
              </div>
              <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                <div className="h-full bg-gradient-to-r from-indigo-500 to-violet-500 rounded-full transition-all" style={{width: `${stats.satisfactionRate}%`}}></div>
              </div>
            </div>
            <div>
              <div className="flex justify-between mb-2">
                <span className="text-sm text-slate-600">Temps de réponse moyen</span>
                <span className="text-sm font-semibold text-emerald-600">{stats.avgResponseTime}</span>
              </div>
              <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                <div className="h-full bg-gradient-to-r from-emerald-400 to-teal-500 rounded-full" style={{width: '85%'}}></div>
              </div>
            </div>
            <div>
              <div className="flex justify-between mb-2">
                <span className="text-sm text-slate-600">Satisfaction client</span>
                <span className="text-sm font-semibold text-slate-900">92%</span>
              </div>
              <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                <div className="h-full bg-gradient-to-r from-violet-400 to-purple-500 rounded-full" style={{width: '92%'}}></div>
              </div>
            </div>
          </div>
        </div>

        {/* Activity */}
        <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
          <h3 className="font-semibold text-slate-900 flex items-center gap-2 mb-4">
            <History size={20} className="text-indigo-500" /> Activité Récente
          </h3>
          <div className="space-y-4 max-h-64 overflow-y-auto">
            {transferHistory.slice(0, 5).map((item, i) => (
              <div key={i} className="flex gap-3">
                <div className="w-2 h-2 rounded-full bg-emerald-500 mt-2 flex-shrink-0"></div>
                <div>
                  <p className="text-sm text-slate-700"><span className="font-medium">{item.customer_name}</span> - Résolu</p>
                  <p className="text-xs text-slate-400">{new Date(item.resolvedAt).toLocaleTimeString('fr-FR')}</p>
                </div>
              </div>
            ))}
            {transferHistory.length === 0 && <p className="text-sm text-slate-400 text-center py-4">Aucune activité</p>}
          </div>
        </div>
      </div>

      {/* System Health */}
      <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
        <div className="flex items-center justify-between mb-6">
          <h3 className="font-semibold text-slate-900 flex items-center gap-2">
            <Server size={20} className="text-indigo-500" /> Santé du Système
          </h3>
          <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full text-sm font-medium ${botHealth.status === 'healthy' ? 'bg-emerald-50 text-emerald-700' : 'bg-red-50 text-red-700'}`}>
            <span className={`w-2 h-2 rounded-full ${botHealth.status === 'healthy' ? 'bg-emerald-500' : 'bg-red-500'}`}></span>
            {botHealth.status === 'healthy' ? 'Opérationnel' : 'Problème'}
          </div>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="p-4 bg-slate-50 rounded-xl">
            <div className="flex items-center gap-2 text-slate-500 mb-2"><Cpu size={16} /> CPU</div>
            <div className="h-1.5 bg-slate-200 rounded-full overflow-hidden mb-1">
              <div className="h-full bg-indigo-500 rounded-full" style={{width: `${botHealth.cpuUsage}%`}}></div>
            </div>
            <p className="text-sm font-semibold text-slate-700">{botHealth.cpuUsage}%</p>
          </div>
          <div className="p-4 bg-slate-50 rounded-xl">
            <div className="flex items-center gap-2 text-slate-500 mb-2"><HardDrive size={16} /> Mémoire</div>
            <div className="h-1.5 bg-slate-200 rounded-full overflow-hidden mb-1">
              <div className="h-full bg-violet-500 rounded-full" style={{width: `${botHealth.memoryUsage}%`}}></div>
            </div>
            <p className="text-sm font-semibold text-slate-700">{botHealth.memoryUsage}%</p>
          </div>
          <div className="p-4 bg-slate-50 rounded-xl">
            <div className="flex items-center gap-2 text-slate-500 mb-2"><Globe size={16} /> Latence API</div>
            <p className="text-lg font-semibold text-emerald-600">{botHealth.apiLatency}ms</p>
          </div>
          <div className="p-4 bg-slate-50 rounded-xl">
            <div className="flex items-center gap-2 text-slate-500 mb-2"><Clock size={16} /> Uptime</div>
            <p className="text-lg font-semibold text-slate-700">{botHealth.uptime}</p>
          </div>
        </div>
      </div>
    </div>
  )

  // ==================== RENDER TRANSFERS ====================
  const renderTransfers = () => {
    const filtered = pendingTransfers.filter(t => 
      !searchQuery || t.customer_name?.toLowerCase().includes(searchQuery.toLowerCase()) || t.customer_email?.toLowerCase().includes(searchQuery.toLowerCase())
    )

    return (
      <div className="space-y-6 animate-fade-in">
        {/* Toolbar */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <h2 className="text-xl font-bold text-slate-900">Centre de Support</h2>
            {stats.pendingTransfers > 0 && (
              <span className="px-2.5 py-1 bg-amber-100 text-amber-700 text-xs font-semibold rounded-full">{stats.pendingTransfers} en attente</span>
            )}
          </div>
          <div className="flex items-center gap-3">
            <div className="relative">
              <Search size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
              <input 
                type="text"
                placeholder="Rechercher..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10 pr-4 py-2 border border-slate-200 rounded-xl bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent w-64"
              />
            </div>
            <button onClick={loadStats} className="p-2 hover:bg-slate-100 rounded-lg transition-colors">
              <RefreshCw size={18} className="text-slate-500" />
            </button>
          </div>
        </div>

        {/* Transfer Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {filtered.map(transfer => (
            <div 
              key={transfer.id}
              onClick={() => { setSelectedTransfer(transfer); setShowModal(true); }}
              className={`bg-white rounded-2xl p-5 shadow-sm border border-slate-100 hover:shadow-lg hover:border-indigo-200 transition-all cursor-pointer ${transfer.isNew ? 'ring-2 ring-amber-400 animate-slide-in' : ''}`}
            >
              <div className="flex items-start gap-3 mb-4">
                <div className="w-10 h-10 rounded-full bg-gradient-to-br from-indigo-500 to-violet-500 flex items-center justify-center text-white font-semibold">
                  {transfer.customer_name?.[0] || 'C'}
                </div>
                <div className="flex-1 min-w-0">
                  <h4 className="font-semibold text-slate-900 truncate">{transfer.customer_name || 'Client'}</h4>
                  <p className="text-sm text-slate-500 truncate">{transfer.customer_email}</p>
                </div>
              </div>
              
              <div className="flex items-center gap-2 mb-3">
                <span className="px-2 py-1 bg-amber-50 text-amber-700 text-xs font-medium rounded-lg flex items-center gap-1">
                  <AlertCircle size={12} /> {transfer.reason}
                </span>
              </div>
              
              <p className="text-sm text-slate-600 italic mb-4 line-clamp-2">"{transfer.message}"</p>
              
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400 flex items-center gap-1">
                  <Clock size={12} /> {new Date(transfer.timestamp).toLocaleTimeString('fr-FR')}
                </span>
                <div className="flex gap-2">
                  <button 
                    onClick={(e) => { e.stopPropagation(); handleResolve(transfer.id); }}
                    className="px-3 py-1.5 bg-emerald-500 hover:bg-emerald-600 text-white text-xs font-medium rounded-lg flex items-center gap-1 transition-colors"
                  >
                    <CheckCircle2 size={14} /> Résoudre
                  </button>
                  <button 
                    onClick={(e) => { e.stopPropagation(); window.location.href = `mailto:${transfer.customer_email}`; }}
                    className="p-1.5 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-lg transition-colors"
                  >
                    <Mail size={14} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>

        {filtered.length === 0 && (
          <div className="text-center py-16 bg-white rounded-2xl border border-dashed border-slate-200">
            <Sparkles size={48} className="mx-auto text-slate-300 mb-4" />
            <h3 className="text-lg font-medium text-slate-700 mb-1">Aucun transfert en attente</h3>
            <p className="text-sm text-slate-400">Tous les problèmes clients sont résolus !</p>
          </div>
        )}

        {/* History */}
        {transferHistory.length > 0 && (
          <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
            <h3 className="font-semibold text-slate-900 flex items-center gap-2 mb-4">
              <History size={20} className="text-indigo-500" /> Historique des résolutions
            </h3>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-slate-100">
                    <th className="text-left py-3 px-4 text-xs font-semibold text-slate-500 uppercase">Client</th>
                    <th className="text-left py-3 px-4 text-xs font-semibold text-slate-500 uppercase">Raison</th>
                    <th className="text-left py-3 px-4 text-xs font-semibold text-slate-500 uppercase">Date</th>
                    <th className="text-left py-3 px-4 text-xs font-semibold text-slate-500 uppercase">Statut</th>
                  </tr>
                </thead>
                <tbody>
                  {transferHistory.slice(0, 10).map((item, i) => (
                    <tr key={i} className="border-b border-slate-50 hover:bg-slate-50">
                      <td className="py-3 px-4">
                        <div className="flex items-center gap-2">
                          <div className="w-8 h-8 rounded-full bg-slate-200 flex items-center justify-center text-sm font-medium text-slate-600">{item.customer_name?.[0]}</div>
                          <span className="text-sm text-slate-700">{item.customer_name}</span>
                        </div>
                      </td>
                      <td className="py-3 px-4 text-sm text-slate-600">{item.reason}</td>
                      <td className="py-3 px-4 text-sm text-slate-500">{new Date(item.resolvedAt).toLocaleDateString('fr-FR')}</td>
                      <td className="py-3 px-4"><span className="px-2 py-1 bg-emerald-50 text-emerald-700 text-xs font-medium rounded-full">Résolu</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    )
  }

  // ==================== RENDER CONFIG ====================
  const renderConfig = () => (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-slate-900">Configuration</h2>
          <p className="text-sm text-slate-500">Paramètres de connexion et personnalisation du bot</p>
        </div>
        <button 
          onClick={saveConfig}
          className={`px-4 py-2 rounded-xl font-medium flex items-center gap-2 transition-all ${configSaved ? 'bg-emerald-500 text-white' : 'bg-indigo-500 hover:bg-indigo-600 text-white'}`}
        >
          {configSaved ? <><Check size={18} /> Enregistré</> : <><Save size={18} /> Enregistrer</>}
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Shop Connection */}
        <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 rounded-xl bg-indigo-50 flex items-center justify-center text-indigo-500"><Store size={20} /></div>
            <div>
              <h3 className="font-semibold text-slate-900">Connexion Boutique</h3>
              <p className="text-sm text-slate-500">API Chariow</p>
            </div>
          </div>
          
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">Nom de la boutique</label>
              <input 
                type="text"
                value={config.shopName}
                onChange={(e) => setConfig(prev => ({...prev, shopName: e.target.value}))}
                className="w-full px-4 py-2.5 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                placeholder="Ma Boutique"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">Clé API</label>
              <div className="flex gap-2">
                <div className="relative flex-1">
                  <input 
                    type={config.apiKeyVisible ? 'text' : 'password'}
                    value={config.apiKey}
                    onChange={(e) => setConfig(prev => ({...prev, apiKey: e.target.value}))}
                    className="w-full px-4 py-2.5 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent pr-20"
                    placeholder="sk_live_..."
                  />
                  <div className="absolute right-2 top-1/2 -translate-y-1/2 flex gap-1">
                    <button onClick={() => setConfig(prev => ({...prev, apiKeyVisible: !prev.apiKeyVisible}))} className="p-1.5 hover:bg-slate-100 rounded-lg">
                      {config.apiKeyVisible ? <EyeOff size={16} className="text-slate-400" /> : <Eye size={16} className="text-slate-400" />}
                    </button>
                    <button onClick={copyApiKey} className="p-1.5 hover:bg-slate-100 rounded-lg">
                      {copiedKey ? <Check size={16} className="text-emerald-500" /> : <Copy size={16} className="text-slate-400" />}
                    </button>
                  </div>
                </div>
              </div>
              <p className="mt-1.5 text-xs text-slate-400">Trouvez votre clé API dans les paramètres Chariow</p>
            </div>
            <div className="flex items-center gap-2 p-3 bg-emerald-50 rounded-xl">
              <div className="w-2 h-2 rounded-full bg-emerald-500"></div>
              <span className="text-sm text-emerald-700">Connecté à api.chariow.com</span>
            </div>
          </div>
        </div>

        {/* Notifications */}
        <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 rounded-xl bg-amber-50 flex items-center justify-center text-amber-500"><Bell size={20} /></div>
            <div>
              <h3 className="font-semibold text-slate-900">Notifications</h3>
              <p className="text-sm text-slate-500">Alertes de transfert</p>
            </div>
          </div>
          
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">Email du support</label>
              <input 
                type="email"
                value={config.supportEmail}
                onChange={(e) => setConfig(prev => ({...prev, supportEmail: e.target.value}))}
                className="w-full px-4 py-2.5 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500"
                placeholder="support@monsite.com"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">Webhook URL</label>
              <input 
                type="url"
                value={config.webhookUrl}
                onChange={(e) => setConfig(prev => ({...prev, webhookUrl: e.target.value}))}
                className="w-full px-4 py-2.5 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500"
                placeholder="https://hooks.slack.com/..."
              />
            </div>
            <div className="space-y-3 pt-2">
              <label className="flex items-center justify-between cursor-pointer">
                <span className="text-sm text-slate-700">Notifications navigateur</span>
                <div className={`w-11 h-6 rounded-full transition-colors ${config.enableNotifications ? 'bg-indigo-500' : 'bg-slate-200'}`} onClick={() => setConfig(prev => ({...prev, enableNotifications: !prev.enableNotifications}))}>
                  <div className={`w-5 h-5 bg-white rounded-full shadow-sm transition-transform mt-0.5 ${config.enableNotifications ? 'translate-x-5.5 ml-0.5' : 'translate-x-0.5'}`}></div>
                </div>
              </label>
              <label className="flex items-center justify-between cursor-pointer">
                <span className="text-sm text-slate-700">Alertes sonores</span>
                <div className={`w-11 h-6 rounded-full transition-colors ${config.enableSoundAlerts ? 'bg-indigo-500' : 'bg-slate-200'}`} onClick={() => setConfig(prev => ({...prev, enableSoundAlerts: !prev.enableSoundAlerts}))}>
                  <div className={`w-5 h-5 bg-white rounded-full shadow-sm transition-transform mt-0.5 ${config.enableSoundAlerts ? 'translate-x-5.5 ml-0.5' : 'translate-x-0.5'}`}></div>
                </div>
              </label>
            </div>
          </div>
        </div>

        {/* Bot Settings */}
        <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 rounded-xl bg-violet-50 flex items-center justify-center text-violet-500"><Bot size={20} /></div>
            <div>
              <h3 className="font-semibold text-slate-900">Comportement du Bot</h3>
              <p className="text-sm text-slate-500">Personnalisation</p>
            </div>
          </div>
          
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">Délai avant transfert auto (sec)</label>
              <input 
                type="number"
                value={config.autoTransferDelay}
                onChange={(e) => setConfig(prev => ({...prev, autoTransferDelay: parseInt(e.target.value)}))}
                className="w-full px-4 py-2.5 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500"
                min="10" max="120"
              />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1.5">Ouverture</label>
                <input 
                  type="time"
                  value={config.workingHoursStart}
                  onChange={(e) => setConfig(prev => ({...prev, workingHoursStart: e.target.value}))}
                  className="w-full px-4 py-2.5 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1.5">Fermeture</label>
                <input 
                  type="time"
                  value={config.workingHoursEnd}
                  onChange={(e) => setConfig(prev => ({...prev, workingHoursEnd: e.target.value}))}
                  className="w-full px-4 py-2.5 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">Langue par défaut</label>
              <select 
                value={config.language}
                onChange={(e) => setConfig(prev => ({...prev, language: e.target.value}))}
                className="w-full px-4 py-2.5 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-white"
              >
                <option value="fr">Français</option>
                <option value="en">English</option>
              </select>
            </div>
          </div>
        </div>

        {/* Services */}
        <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 rounded-xl bg-emerald-50 flex items-center justify-center text-emerald-500"><Server size={20} /></div>
            <div>
              <h3 className="font-semibold text-slate-900">État des Services</h3>
              <p className="text-sm text-slate-500">Connexions externes</p>
            </div>
          </div>
          
          <div className="space-y-3">
            {services.map((service, i) => (
              <div key={i} className="flex items-center justify-between p-3 bg-slate-50 rounded-xl">
                <div className="flex items-center gap-3">
                  <service.icon size={18} className="text-slate-500" />
                  <span className="text-sm font-medium text-slate-700">{service.name}</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-xs text-slate-400">{service.latency}</span>
                  <span className={`flex items-center gap-1 text-xs font-medium px-2 py-1 rounded-full ${service.status === 'online' ? 'bg-emerald-50 text-emerald-600' : 'bg-red-50 text-red-600'}`}>
                    {service.status === 'online' ? <Link size={12} /> : <Unlink size={12} />}
                    {service.status === 'online' ? 'Connecté' : 'Erreur'}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )

  // ==================== MAIN RENDER ====================
  return (
    <div className="flex min-h-screen bg-slate-50">
      {/* Sidebar */}
      <aside className={`${sidebarOpen ? 'w-64' : 'w-20'} bg-white border-r border-slate-200 flex flex-col transition-all duration-300 sticky top-0 h-screen`}>
        <div className="p-6 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-500 to-violet-500 flex items-center justify-center">
            <Zap size={20} fill="white" className="text-white" />
          </div>
          {sidebarOpen && <span className="font-bold text-lg text-slate-900">Chariow<span className="text-indigo-500">Bot</span></span>}
        </div>

        <nav className="flex-1 px-4">
          <p className={`text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3 ${sidebarOpen ? '' : 'text-center'}`}>{sidebarOpen ? 'Menu' : '•••'}</p>
          <div className="space-y-1">
            {navItems.map(item => (
              <button
                key={item.id}
                onClick={() => setActiveSection(item.id)}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all ${activeSection === item.id ? 'bg-indigo-50 text-indigo-600' : 'text-slate-600 hover:bg-slate-50'}`}
              >
                <item.icon size={20} />
                {sidebarOpen && <span className="flex-1 text-left">{item.label}</span>}
                {sidebarOpen && item.badge > 0 && (
                  <span className="px-2 py-0.5 bg-amber-100 text-amber-700 text-xs font-semibold rounded-full">{item.badge}</span>
                )}
              </button>
            ))}
          </div>
        </nav>

        <div className="p-4 border-t border-slate-100">
          <button 
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium text-slate-600 hover:bg-slate-50 transition-all"
          >
            {sidebarOpen ? <ChevronLeft size={20} /> : <ChevronRight size={20} />}
            {sidebarOpen && <span>Réduire</span>}
          </button>
        </div>
      </aside>

      {/* Main */}
      <main className="flex-1 flex flex-col">
        {/* Topbar */}
        <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-6 sticky top-0 z-10">
          <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full text-sm font-medium ${connected ? 'bg-emerald-50 text-emerald-700' : 'bg-red-50 text-red-700'}`}>
            {connected ? <Wifi size={14} /> : <WifiOff size={14} />}
            {connected ? 'Connecté' : 'Déconnecté'}
          </div>
          <div className="flex items-center gap-4">
            <button onClick={() => Notification.requestPermission()} className="p-2 hover:bg-slate-100 rounded-lg transition-colors"><Bell size={18} className="text-slate-500" /></button>
            <button onClick={loadStats} className="p-2 hover:bg-slate-100 rounded-lg transition-colors"><RefreshCw size={18} className="text-slate-500" /></button>
            <div className="flex items-center gap-2">
              <img src="https://ui-avatars.com/api/?name=Admin&background=667eea&color=fff&size=32" alt="" className="w-8 h-8 rounded-full" />
              <span className="text-sm font-medium text-slate-700">Admin</span>
            </div>
          </div>
        </header>

        {/* Content */}
        <div className="flex-1 p-6 overflow-auto">
          {activeSection === 'dashboard' && renderDashboard()}
          {activeSection === 'transfers' && renderTransfers()}
          {activeSection === 'config' && renderConfig()}
        </div>
      </main>

      {/* Modal */}
      {showModal && selectedTransfer && (
        <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-50 p-4" onClick={() => setShowModal(false)}>
          <div className="bg-white rounded-2xl w-full max-w-lg shadow-2xl animate-fade-in" onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between p-6 border-b border-slate-100">
              <h2 className="text-lg font-bold text-slate-900">Détails du transfert</h2>
              <button onClick={() => setShowModal(false)} className="p-2 hover:bg-slate-100 rounded-lg"><X size={20} className="text-slate-400" /></button>
            </div>
            <div className="p-6 space-y-5">
              <div className="flex items-center gap-4 p-4 bg-slate-50 rounded-xl">
                <div className="w-12 h-12 rounded-full bg-gradient-to-br from-indigo-500 to-violet-500 flex items-center justify-center text-white text-lg font-bold">{selectedTransfer.customer_name?.[0]}</div>
                <div>
                  <h3 className="font-semibold text-slate-900">{selectedTransfer.customer_name}</h3>
                  <p className="text-sm text-slate-500">{selectedTransfer.customer_email}</p>
                </div>
              </div>
              <div>
                <label className="text-xs font-semibold text-slate-400 uppercase flex items-center gap-1"><AlertCircle size={12} /> Raison</label>
                <div className="mt-1 p-3 bg-amber-50 rounded-xl text-amber-800 font-medium">{selectedTransfer.reason}</div>
              </div>
              <div>
                <label className="text-xs font-semibold text-slate-400 uppercase flex items-center gap-1"><MessageSquare size={12} /> Message</label>
                <div className="mt-1 p-3 bg-slate-50 rounded-xl text-slate-700 italic border-l-4 border-indigo-500">"{selectedTransfer.message}"</div>
              </div>
              <div className="text-sm text-slate-500 flex items-center gap-1"><Clock size={14} /> Reçu le {new Date(selectedTransfer.timestamp).toLocaleString('fr-FR')}</div>
            </div>
            <div className="flex gap-3 p-6 border-t border-slate-100">
              <button onClick={() => window.location.href = `mailto:${selectedTransfer.customer_email}`} className="flex-1 px-4 py-2.5 border border-slate-200 rounded-xl font-medium text-slate-700 hover:bg-slate-50 flex items-center justify-center gap-2 transition-colors">
                <Mail size={18} /> Contacter
              </button>
              <button onClick={() => handleResolve(selectedTransfer.id)} className="flex-1 px-4 py-2.5 bg-emerald-500 hover:bg-emerald-600 text-white rounded-xl font-medium flex items-center justify-center gap-2 transition-colors">
                <CheckCircle2 size={18} /> Résoudre
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default AdminPanel
