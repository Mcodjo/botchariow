import { create } from 'zustand'
import { persist } from 'zustand/middleware'

// Store pour l'authentification et les données du vendeur
export const useAuthStore = create(
  persist(
    (set, get) => ({
      // État utilisateur
      user: null,
      isAuthenticated: false,
      
      // Configuration du bot du vendeur
      botConfig: {
        botName: 'Assistant',
        shopName: 'Ma Boutique',
        welcomeMessage: 'Bonjour ! 👋 Comment puis-je vous aider ?',
        primaryColor: '#9333ea',
        supportEmail: '',
        supportWhatsapp: '',
        chariowApiKey: '',
        groqApiKey: '',
        webhookUrl: '',
      },
      
      // Actions
      login: (email, password) => {
        // Simulation de connexion (en prod, appeler une vraie API)
        const users = JSON.parse(localStorage.getItem('chariow_users') || '[]')
        const user = users.find(u => u.email === email && u.password === password)
        
        if (user) {
          set({ 
            user: { id: user.id, email: user.email, name: user.name },
            isAuthenticated: true,
            botConfig: user.botConfig || get().botConfig
          })
          return { success: true }
        }
        return { success: false, error: 'Email ou mot de passe incorrect' }
      },
      
      register: (name, email, password) => {
        const users = JSON.parse(localStorage.getItem('chariow_users') || '[]')
        
        if (users.find(u => u.email === email)) {
          return { success: false, error: 'Cet email est déjà utilisé' }
        }
        
        const newUser = {
          id: Date.now().toString(),
          name,
          email,
          password,
          botConfig: get().botConfig,
          createdAt: new Date().toISOString()
        }
        
        users.push(newUser)
        localStorage.setItem('chariow_users', JSON.stringify(users))
        
        set({ 
          user: { id: newUser.id, email: newUser.email, name: newUser.name },
          isAuthenticated: true 
        })
        
        return { success: true }
      },
      
      logout: () => {
        set({ user: null, isAuthenticated: false })
      },
      
      updateBotConfig: (config) => {
        const newConfig = { ...get().botConfig, ...config }
        set({ botConfig: newConfig })
        
        // Sauvegarder dans les users
        const users = JSON.parse(localStorage.getItem('chariow_users') || '[]')
        const userIndex = users.findIndex(u => u.id === get().user?.id)
        if (userIndex !== -1) {
          users[userIndex].botConfig = newConfig
          localStorage.setItem('chariow_users', JSON.stringify(users))
        }
      },
    }),
    {
      name: 'chariow-auth-storage',
      partialize: (state) => ({ 
        user: state.user, 
        isAuthenticated: state.isAuthenticated,
        botConfig: state.botConfig 
      }),
    }
  )
)
