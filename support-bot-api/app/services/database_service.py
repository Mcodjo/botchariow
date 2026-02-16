"""
Service de base de données PostgreSQL pour le bot Chariow
"""
import os
import asyncpg
from datetime import datetime, date
from typing import Optional, Dict, List, Any
from contextlib import asynccontextmanager

class DatabaseService:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
        self.database_url = os.getenv(
            "DATABASE_URL",
            f"postgresql://{os.getenv('DB_USER', 'chariow')}:{os.getenv('DB_PASSWORD', 'ChariowBot2024!')}@{os.getenv('DB_HOST', 'localhost')}:{os.getenv('DB_PORT', '5432')}/{os.getenv('DB_NAME', 'chariow_bot')}"
        )
    
    async def connect(self):
        """Établir la connexion au pool de base de données"""
        if self.pool is None:
            try:
                self.pool = await asyncpg.create_pool(
                    self.database_url,
                    min_size=2,
                    max_size=10,
                    command_timeout=60
                )
                print("✅ Connexion PostgreSQL établie")
            except Exception as e:
                print(f"⚠️ Impossible de se connecter à PostgreSQL: {e}")
                print("ℹ️ Le bot fonctionne en mode mémoire (données non persistées)")
    
    async def disconnect(self):
        """Fermer le pool de connexions"""
        if self.pool:
            await self.pool.close()
            self.pool = None
            print("🔌 Connexion PostgreSQL fermée")
    
    @property
    def is_connected(self) -> bool:
        return self.pool is not None
    
    @asynccontextmanager
    async def acquire(self):
        """Acquérir une connexion du pool"""
        if not self.pool:
            raise Exception("Database not connected")
        async with self.pool.acquire() as conn:
            yield conn

    # ==================== CONVERSATIONS ====================
    
    async def create_conversation(self, conversation_id: str, email: str, 
                                  customer_name: str = None, customer_id: str = None) -> Optional[int]:
        """Créer une nouvelle conversation"""
        if not self.pool:
            return None
        async with self.acquire() as conn:
            result = await conn.fetchrow("""
                INSERT INTO conversations (conversation_id, email, customer_name, customer_id)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (conversation_id) DO UPDATE SET 
                    last_message_at = CURRENT_TIMESTAMP,
                    total_messages = conversations.total_messages + 1
                RETURNING id
            """, conversation_id, email, customer_name, customer_id)
            
            # Incrémenter stats
            await conn.execute("SELECT increment_daily_stat('total_conversations', 1)")
            return result['id'] if result else None
    
    async def update_conversation(self, conversation_id: str, **kwargs) -> bool:
        """Mettre à jour une conversation"""
        if not self.pool:
            return False
        
        set_clauses = []
        values = [conversation_id]
        idx = 2
        
        for key, value in kwargs.items():
            if key in ['status', 'is_authenticated', 'customer_name', 'customer_id', 'ended_at']:
                set_clauses.append(f"{key} = ${idx}")
                values.append(value)
                idx += 1
        
        if not set_clauses:
            return False
            
        set_clauses.append("last_message_at = CURRENT_TIMESTAMP")
        set_clauses.append("total_messages = total_messages + 1")
        
        async with self.acquire() as conn:
            await conn.execute(f"""
                UPDATE conversations SET {', '.join(set_clauses)}
                WHERE conversation_id = $1
            """, *values)
            return True
    
    async def get_conversation(self, conversation_id: str) -> Optional[Dict]:
        """Récupérer une conversation"""
        if not self.pool:
            return None
        async with self.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT * FROM conversations WHERE conversation_id = $1
            """, conversation_id)
            return dict(row) if row else None
    
    async def get_active_conversations_count(self) -> int:
        """Compter les conversations actives"""
        if not self.pool:
            return 0
        async with self.acquire() as conn:
            result = await conn.fetchval("""
                SELECT COUNT(*) FROM conversations WHERE status = 'active'
            """)
            return result or 0

    # ==================== MESSAGES ====================
    
    async def save_message(self, conversation_id: str, role: str, content: str, 
                          tokens_used: int = 0) -> Optional[int]:
        """Sauvegarder un message"""
        if not self.pool:
            return None
        async with self.acquire() as conn:
            result = await conn.fetchrow("""
                INSERT INTO messages (conversation_id, role, content, tokens_used)
                VALUES ($1, $2, $3, $4)
                RETURNING id
            """, conversation_id, role, content, tokens_used)
            
            # Incrémenter stats
            await conn.execute("SELECT increment_daily_stat('total_messages', 1)")
            return result['id'] if result else None
    
    async def get_messages(self, conversation_id: str, limit: int = 50) -> List[Dict]:
        """Récupérer les messages d'une conversation"""
        if not self.pool:
            return []
        async with self.acquire() as conn:
            rows = await conn.fetch("""
                SELECT role, content, created_at FROM messages 
                WHERE conversation_id = $1 
                ORDER BY created_at DESC LIMIT $2
            """, conversation_id, limit)
            return [dict(row) for row in rows][::-1]

    # ==================== TRANSFERTS ====================
    
    async def create_transfer(self, customer_email: str, reason: str, message: str = None,
                              customer_name: str = None, customer_id: str = None,
                              conversation_id: str = None, urgency: str = 'normal') -> Optional[int]:
        """Créer un nouveau transfert"""
        if not self.pool:
            return None
        async with self.acquire() as conn:
            result = await conn.fetchrow("""
                INSERT INTO transfers (conversation_id, customer_email, customer_name, 
                                       customer_id, reason, message, urgency)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
                RETURNING id
            """, conversation_id, customer_email, customer_name, customer_id, reason, message, urgency)
            
            # Incrémenter stats
            await conn.execute("SELECT increment_daily_stat('transfers_created', 1)")
            return result['id'] if result else None
    
    async def get_pending_transfers(self) -> List[Dict]:
        """Récupérer les transferts en attente"""
        if not self.pool:
            return []
        async with self.acquire() as conn:
            rows = await conn.fetch("""
                SELECT id, conversation_id, customer_email, customer_name, 
                       reason, message, urgency, status, created_at
                FROM transfers 
                WHERE status = 'pending'
                ORDER BY 
                    CASE urgency WHEN 'urgent' THEN 1 WHEN 'high' THEN 2 ELSE 3 END,
                    created_at ASC
            """)
            return [dict(row) for row in rows]
    
    async def get_pending_transfers_count(self) -> int:
        """Compter les transferts en attente"""
        if not self.pool:
            return 0
        async with self.acquire() as conn:
            result = await conn.fetchval("""
                SELECT COUNT(*) FROM transfers WHERE status = 'pending'
            """)
            return result or 0
    
    async def resolve_transfer(self, transfer_id: int, resolution_notes: str = None) -> bool:
        """Résoudre un transfert"""
        if not self.pool:
            return False
        async with self.acquire() as conn:
            await conn.execute("""
                UPDATE transfers SET 
                    status = 'resolved',
                    resolved_at = CURRENT_TIMESTAMP,
                    resolution_notes = $2
                WHERE id = $1
            """, transfer_id, resolution_notes)
            
            # Incrémenter stats
            await conn.execute("SELECT increment_daily_stat('transfers_resolved', 1)")
            return True
    
    async def get_transfer_history(self, limit: int = 50) -> List[Dict]:
        """Récupérer l'historique des transferts résolus"""
        if not self.pool:
            return []
        async with self.acquire() as conn:
            rows = await conn.fetch("""
                SELECT id, customer_email, customer_name, reason, message, 
                       resolved_at, resolution_notes, created_at
                FROM transfers 
                WHERE status = 'resolved'
                ORDER BY resolved_at DESC
                LIMIT $1
            """, limit)
            return [dict(row) for row in rows]

    # ==================== OTP ====================
    
    async def save_otp(self, email: str, code: str, expires_at: datetime) -> bool:
        """Sauvegarder un code OTP"""
        if not self.pool:
            return False
        async with self.acquire() as conn:
            await conn.execute("""
                INSERT INTO otp_codes (email, code, expires_at)
                VALUES ($1, $2, $3)
                ON CONFLICT DO NOTHING
            """, email, code, expires_at)
            
            # Incrémenter stats
            await conn.execute("SELECT increment_daily_stat('otp_sent', 1)")
            return True
    
    async def verify_otp(self, email: str, code: str) -> bool:
        """Vérifier et consommer un code OTP"""
        if not self.pool:
            return False
        async with self.acquire() as conn:
            result = await conn.fetchrow("""
                DELETE FROM otp_codes 
                WHERE email = $1 AND code = $2 AND expires_at > CURRENT_TIMESTAMP
                RETURNING id
            """, email, code)
            
            if result:
                await conn.execute("SELECT increment_daily_stat('otp_verified', 1)")
                return True
            return False

    # ==================== STATISTIQUES ====================
    
    async def get_dashboard_stats(self) -> Dict[str, Any]:
        """Récupérer les statistiques pour le dashboard"""
        if not self.pool:
            return {
                "activeConversations": 0,
                "pendingTransfers": 0,
                "resolvedToday": 0,
                "otpSentToday": 0,
                "totalConversationsToday": 0
            }
        
        async with self.acquire() as conn:
            # Stats en temps réel
            active_convs = await conn.fetchval(
                "SELECT COUNT(*) FROM conversations WHERE status = 'active'"
            ) or 0
            
            pending_transfers = await conn.fetchval(
                "SELECT COUNT(*) FROM transfers WHERE status = 'pending'"
            ) or 0
            
            resolved_today = await conn.fetchval("""
                SELECT COUNT(*) FROM transfers 
                WHERE status = 'resolved' AND DATE(resolved_at) = CURRENT_DATE
            """) or 0
            
            # Stats journalières
            daily = await conn.fetchrow("""
                SELECT otp_sent, otp_verified, total_conversations, total_messages
                FROM daily_stats WHERE stat_date = CURRENT_DATE
            """)
            
            return {
                "activeConversations": active_convs,
                "pendingTransfers": pending_transfers,
                "resolvedToday": resolved_today,
                "otpSentToday": daily['otp_sent'] if daily else 0,
                "totalConversationsToday": daily['total_conversations'] if daily else 0,
                "totalMessagesToday": daily['total_messages'] if daily else 0
            }
    
    async def get_stats_history(self, days: int = 7) -> List[Dict]:
        """Récupérer l'historique des stats"""
        if not self.pool:
            return []
        async with self.acquire() as conn:
            rows = await conn.fetch("""
                SELECT * FROM daily_stats 
                WHERE stat_date >= CURRENT_DATE - $1
                ORDER BY stat_date DESC
            """, days)
            return [dict(row) for row in rows]

    # ==================== CONFIGURATION ====================
    
    async def get_config(self) -> Dict[str, str]:
        """Récupérer toute la configuration"""
        if not self.pool:
            return {}
        async with self.acquire() as conn:
            rows = await conn.fetch("SELECT config_key, config_value FROM bot_config")
            return {row['config_key']: row['config_value'] for row in rows}
    
    async def set_config(self, key: str, value: str) -> bool:
        """Mettre à jour une valeur de configuration"""
        if not self.pool:
            return False
        async with self.acquire() as conn:
            await conn.execute("""
                INSERT INTO bot_config (config_key, config_value)
                VALUES ($1, $2)
                ON CONFLICT (config_key) DO UPDATE SET 
                    config_value = $2,
                    updated_at = CURRENT_TIMESTAMP
            """, key, value)
            return True

    # ==================== LOGS ====================
    
    async def log_interaction(self, email: str = None, conversation_id: str = None,
                              action_type: str = None, details: Dict = None,
                              ip_address: str = None, user_agent: str = None) -> bool:
        """Logger une interaction"""
        if not self.pool:
            return False
        async with self.acquire() as conn:
            import json
            await conn.execute("""
                INSERT INTO interaction_logs (email, conversation_id, action_type, details, ip_address, user_agent)
                VALUES ($1, $2, $3, $4, $5, $6)
            """, email, conversation_id, action_type, json.dumps(details) if details else None, ip_address, user_agent)
            return True


# Instance globale
db_service = DatabaseService()
