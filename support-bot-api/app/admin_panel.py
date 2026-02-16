"""
Panel d'Administration Support
Interface web pour gérer les transferts vers conseillers
"""

from fastapi import WebSocket, WebSocketDisconnect, HTTPException, Depends
from fastapi.responses import HTMLResponse
from typing import List, Dict, Any
import json
import asyncio
from datetime import datetime


class ConnectionManager:
    """Gestionnaire de connexions WebSocket pour le panel admin"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.pending_transfers: List[Dict[str, Any]] = []
        self.transfer_history: List[Dict[str, Any]] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        
        # Envoyer les transferts en attente au nouveau connecté
        await websocket.send_json({
            "type": "initial_data",
            "pending_transfers": self.pending_transfers,
            "history": self.transfer_history[-50:]  # 50 derniers
        })
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast_transfer(self, transfer_data: Dict[str, Any]):
        """Diffuser un nouveau transfert à tous les admins connectés"""
        # Ajouter aux transferts en attente
        transfer_data["status"] = "pending"
        transfer_data["created_at"] = datetime.now().isoformat()
        self.pending_transfers.append(transfer_data)
        
        # Diffuser à tous les admins
        message = {
            "type": "new_transfer",
            "data": transfer_data
        }
        
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass
    
    async def update_transfer_status(self, transfer_id: str, status: str, agent_name: str = None):
        """Mettre à jour le statut d'un transfert"""
        for transfer in self.pending_transfers:
            if transfer.get("id") == transfer_id:
                transfer["status"] = status
                transfer["agent_name"] = agent_name
                transfer["handled_at"] = datetime.now().isoformat()
                
                # Si résolu, déplacer vers l'historique
                if status == "resolved":
                    self.transfer_history.append(transfer)
                    self.pending_transfers.remove(transfer)
                
                # Notifier tous les admins
                for connection in self.active_connections:
                    try:
                        await connection.send_json({
                            "type": "transfer_updated",
                            "data": transfer
                        })
                    except:
                        pass
                break


manager = ConnectionManager()


def get_admin_html():
    """Interface HTML du panel admin"""
    return """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Panel Support - Chariow Bot</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        .header {
            background: white;
            padding: 25px 30px;
            border-radius: 16px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
            margin-bottom: 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .header h1 {
            color: #667eea;
            font-size: 28px;
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .status-badge {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 14px;
            font-weight: 500;
        }
        .status-badge.connected {
            background: #d1fae5;
            color: #065f46;
        }
        .status-badge.disconnected {
            background: #fee2e2;
            color: #991b1b;
        }
        .status-indicator {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            animation: pulse 2s infinite;
        }
        .status-indicator.online { background: #10b981; }
        .status-indicator.offline { background: #ef4444; }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        .grid {
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 30px;
        }
        
        .card {
            background: white;
            border-radius: 16px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
            padding: 25px;
        }
        
        .card-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 2px solid #f3f4f6;
        }
        
        .card-title {
            font-size: 20px;
            font-weight: 600;
            color: #1f2937;
        }
        
        .badge {
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 13px;
            font-weight: 600;
        }
        
        .badge.pending {
            background: #fef3c7;
            color: #92400e;
        }
        
        .badge.in-progress {
            background: #dbeafe;
            color: #1e40af;
        }
        
        .badge.resolved {
            background: #d1fae5;
            color: #065f46;
        }
        
        .transfer-item {
            background: #f9fafb;
            border: 2px solid #e5e7eb;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 15px;
            transition: all 0.3s;
            cursor: pointer;
        }
        
        .transfer-item:hover {
            border-color: #667eea;
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.1);
        }
        
        .transfer-item.new {
            animation: slideIn 0.5s;
            border-color: #f59e0b;
            background: #fffbeb;
        }
        
        @keyframes slideIn {
            from {
                transform: translateX(-20px);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        
        .transfer-header {
            display: flex;
            justify-content: space-between;
            align-items: start;
            margin-bottom: 12px;
        }
        
        .customer-info {
            flex: 1;
        }
        
        .customer-name {
            font-size: 16px;
            font-weight: 600;
            color: #1f2937;
            margin-bottom: 4px;
        }
        
        .customer-email {
            font-size: 13px;
            color: #6b7280;
        }
        
        .reason-tag {
            background: #fef3c7;
            color: #92400e;
            padding: 6px 12px;
            border-radius: 8px;
            font-size: 12px;
            font-weight: 600;
        }
        
        .message-preview {
            background: white;
            padding: 12px;
            border-radius: 8px;
            margin: 12px 0;
            font-size: 14px;
            color: #4b5563;
            font-style: italic;
            border-left: 3px solid #667eea;
        }
        
        .transfer-meta {
            display: flex;
            gap: 15px;
            font-size: 12px;
            color: #9ca3af;
            margin-bottom: 15px;
        }
        
        .meta-item {
            display: flex;
            align-items: center;
            gap: 5px;
        }
        
        .action-buttons {
            display: flex;
            gap: 10px;
        }
        
        .btn {
            padding: 10px 20px;
            border: none;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }
        
        .btn-primary {
            background: #667eea;
            color: white;
        }
        
        .btn-primary:hover {
            background: #5568d3;
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        }
        
        .btn-success {
            background: #10b981;
            color: white;
        }
        
        .btn-success:hover {
            background: #059669;
        }
        
        .btn-secondary {
            background: #f3f4f6;
            color: #4b5563;
        }
        
        .btn-secondary:hover {
            background: #e5e7eb;
        }
        
        .stats {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 15px;
            margin-bottom: 20px;
        }
        
        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 12px;
            text-align: center;
        }
        
        .stat-value {
            font-size: 32px;
            font-weight: bold;
            margin-bottom: 5px;
        }
        
        .stat-label {
            font-size: 13px;
            opacity: 0.9;
        }
        
        .empty-state {
            text-align: center;
            padding: 60px 20px;
            color: #9ca3af;
        }
        
        .empty-state-icon {
            font-size: 64px;
            margin-bottom: 20px;
        }
        
        .empty-state-text {
            font-size: 18px;
            font-weight: 500;
        }
        
        .history-item {
            padding: 15px;
            border-bottom: 1px solid #f3f4f6;
            font-size: 14px;
        }
        
        .history-item:last-child {
            border-bottom: none;
        }
        
        .history-time {
            color: #9ca3af;
            font-size: 12px;
            display: block;
            margin-top: 5px;
        }
        
        .notification {
            position: fixed;
            top: 20px;
            right: 20px;
            background: white;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.2);
            max-width: 400px;
            z-index: 1000;
            animation: slideInRight 0.5s;
        }
        
        @keyframes slideInRight {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        
        .notification-header {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 10px;
            font-weight: 600;
            color: #1f2937;
        }
        
        .notification-icon {
            font-size: 24px;
        }
        
        @media (max-width: 1024px) {
            .grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>
                🎯 Panel Support Chariow
            </h1>
            <div class="status-badge disconnected" id="connectionStatus">
                <span class="status-indicator offline" id="statusIndicator"></span>
                <span id="statusText">Déconnecté</span>
            </div>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-value" id="pendingCount">0</div>
                <div class="stat-label">En attente</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="todayCount">0</div>
                <div class="stat-label">Aujourd'hui</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="resolvedCount">0</div>
                <div class="stat-label">Résolus</div>
            </div>
        </div>
        
        <div class="grid">
            <div class="card">
                <div class="card-header">
                    <h2 class="card-title">🚨 Transferts en attente</h2>
                    <span class="badge pending" id="pendingBadge">0</span>
                </div>
                <div id="transfersList">
                    <div class="empty-state">
                        <div class="empty-state-icon">💤</div>
                        <div class="empty-state-text">Aucun transfert en attente</div>
                    </div>
                </div>
            </div>
            
            <div class="card">
                <div class="card-header">
                    <h2 class="card-title">📜 Historique récent</h2>
                </div>
                <div id="historyList">
                    <div class="empty-state">
                        <div class="empty-state-icon">📭</div>
                        <div class="empty-state-text">Aucun historique</div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        let ws = null;
        let pendingTransfers = [];
        let history = [];
        
        // Connexion WebSocket
        function connect() {
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            ws = new WebSocket(`${protocol}//${window.location.host}/admin/ws`);
            
            ws.onopen = () => {
                updateConnectionStatus(true);
                console.log('✅ Connecté au serveur');
            };
            
            ws.onclose = () => {
                updateConnectionStatus(false);
                console.log('❌ Déconnecté du serveur');
                // Reconnexion automatique après 3s
                setTimeout(connect, 3000);
            };
            
            ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                handleMessage(data);
            };
            
            ws.onerror = (error) => {
                console.error('Erreur WebSocket:', error);
            };
        }
        
        function updateConnectionStatus(connected) {
            const statusBadge = document.getElementById('connectionStatus');
            const statusIndicator = document.getElementById('statusIndicator');
            const statusText = document.getElementById('statusText');
            
            if (connected) {
                statusBadge.className = 'status-badge connected';
                statusIndicator.className = 'status-indicator online';
                statusText.textContent = 'Connecté';
            } else {
                statusBadge.className = 'status-badge disconnected';
                statusIndicator.className = 'status-indicator offline';
                statusText.textContent = 'Déconnecté';
            }
        }
        
        function handleMessage(data) {
            switch(data.type) {
                case 'initial_data':
                    pendingTransfers = data.pending_transfers || [];
                    history = data.history || [];
                    renderTransfers();
                    renderHistory();
                    updateStats();
                    break;
                    
                case 'new_transfer':
                    playNotificationSound();
                    showNotification(data.data);
                    pendingTransfers.unshift(data.data);
                    renderTransfers();
                    updateStats();
                    break;
                    
                case 'transfer_updated':
                    updateTransfer(data.data);
                    break;
            }
        }
        
        function renderTransfers() {
            const container = document.getElementById('transfersList');
            
            if (pendingTransfers.length === 0) {
                container.innerHTML = `
                    <div class="empty-state">
                        <div class="empty-state-icon">💤</div>
                        <div class="empty-state-text">Aucun transfert en attente</div>
                    </div>
                `;
                return;
            }
            
            container.innerHTML = pendingTransfers.map((transfer, index) => `
                <div class="transfer-item ${index === 0 ? 'new' : ''}" data-id="${transfer.id}">
                    <div class="transfer-header">
                        <div class="customer-info">
                            <div class="customer-name">👤 ${transfer.customer_name}</div>
                            <div class="customer-email">📧 ${transfer.customer_email}</div>
                        </div>
                        <span class="reason-tag">${transfer.reason}</span>
                    </div>
                    
                    <div class="message-preview">"${transfer.message}"</div>
                    
                    <div class="transfer-meta">
                        <span class="meta-item">
                            🆔 ${transfer.conversation_id}
                        </span>
                        <span class="meta-item">
                            🛒 ${transfer.metadata?.orders_count || 0} commandes
                        </span>
                        <span class="meta-item">
                            💰 ${transfer.metadata?.total_spent || 0} XOF
                        </span>
                    </div>
                    
                    <div class="action-buttons">
                        <button class="btn btn-primary" onclick="handleTransfer('${transfer.id}', 'in-progress')">
                            ✋ Prendre en charge
                        </button>
                        <button class="btn btn-success" onclick="handleTransfer('${transfer.id}', 'resolved')">
                            ✅ Marquer résolu
                        </button>
                        <a href="mailto:${transfer.customer_email}" class="btn btn-secondary">
                            📧 Contacter
                        </a>
                    </div>
                </div>
            `).join('');
        }
        
        function renderHistory() {
            const container = document.getElementById('historyList');
            
            if (history.length === 0) {
                container.innerHTML = `
                    <div class="empty-state">
                        <div class="empty-state-icon">📭</div>
                        <div class="empty-state-text">Aucun historique</div>
                    </div>
                `;
                return;
            }
            
            container.innerHTML = history.slice(0, 10).map(item => `
                <div class="history-item">
                    <strong>${item.customer_name}</strong> - ${item.reason}
                    <span class="history-time">
                        ✅ Résolu ${formatTime(item.handled_at)}
                    </span>
                </div>
            `).join('');
        }
        
        function updateStats() {
            document.getElementById('pendingCount').textContent = pendingTransfers.length;
            document.getElementById('pendingBadge').textContent = pendingTransfers.length;
            document.getElementById('todayCount').textContent = (pendingTransfers.length + history.length);
            document.getElementById('resolvedCount').textContent = history.length;
        }
        
        function handleTransfer(transferId, status) {
            const agentName = prompt('Votre nom:') || 'Agent';
            
            if (ws && ws.readyState === WebSocket.OPEN) {
                ws.send(JSON.stringify({
                    action: 'update_status',
                    transfer_id: transferId,
                    status: status,
                    agent_name: agentName
                }));
            }
        }
        
        function updateTransfer(transfer) {
            if (transfer.status === 'resolved') {
                pendingTransfers = pendingTransfers.filter(t => t.id !== transfer.id);
                history.unshift(transfer);
            } else {
                const index = pendingTransfers.findIndex(t => t.id === transfer.id);
                if (index !== -1) {
                    pendingTransfers[index] = transfer;
                }
            }
            
            renderTransfers();
            renderHistory();
            updateStats();
        }
        
        function showNotification(transfer) {
            const notification = document.createElement('div');
            notification.className = 'notification';
            notification.innerHTML = `
                <div class="notification-header">
                    <span class="notification-icon">🚨</span>
                    Nouveau transfert
                </div>
                <div><strong>${transfer.customer_name}</strong></div>
                <div style="color: #6b7280; margin-top: 5px;">${transfer.reason}</div>
            `;
            
            document.body.appendChild(notification);
            
            setTimeout(() => {
                notification.remove();
            }, 5000);
        }
        
        function playNotificationSound() {
            // Son de notification (optionnel)
            const audio = new Audio('data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhBjKM0++5aRsFKHzM8OZXGP'); 
            audio.volume = 0.3;
            audio.play().catch(() => {});
        }
        
        function formatTime(timestamp) {
            if (!timestamp) return '';
            const date = new Date(timestamp);
            const now = new Date();
            const diff = now - date;
            
            if (diff < 60000) return 'à l\'instant';
            if (diff < 3600000) return `il y a ${Math.floor(diff/60000)}min`;
            if (diff < 86400000) return `il y a ${Math.floor(diff/3600000)}h`;
            return date.toLocaleDateString('fr-FR');
        }
        
        // Connexion au démarrage
        connect();
    </script>
</body>
</html>
    """


async def notify_admin_panel(transfer_data: Dict[str, Any]):
    """Envoyer une notification au panel admin"""
    await manager.broadcast_transfer(transfer_data)
