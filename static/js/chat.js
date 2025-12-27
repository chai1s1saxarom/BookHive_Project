// WebSocket соединение для реального чата
class ClubChat {
    constructor(roomId, userId) {
        this.roomId = roomId;
        this.userId = userId;
        this.ws = null;
        this.reconnectInterval = 3000; // 3 секунды
        this.maxReconnectAttempts = 10;
        this.reconnectAttempts = 0;
        
        this.connect();
    }
    
    connect() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/chat/${this.roomId}/`;
        
        this.ws = new WebSocket(wsUrl);
        
        this.ws.onopen = () => {
            console.log('WebSocket соединение установлено');
            this.reconnectAttempts = 0;
            
            // Отправляем информацию о пользователе
            this.send({
                type: 'join',
                user_id: this.userId
            });
        };
        
        this.ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            this.handleMessage(data);
        };
        
        this.ws.onclose = () => {
            console.log('WebSocket соединение закрыто');
            this.reconnect();
        };
        
        this.ws.onerror = (error) => {
            console.error('WebSocket ошибка:', error);
        };
    }
    
    send(data) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify(data));
        }
    }
    
    handleMessage(data) {
        switch (data.type) {
            case 'message':
                this.onNewMessage(data.message);
                break;
            case 'user_joined':
                this.onUserJoined(data.user);
                break;
            case 'user_left':
                this.onUserLeft(data.user_id);
                break;
            case 'typing':
                this.onUserTyping(data.user_id);
                break;
        }
    }
    
    onNewMessage(message) {
        // Обработка нового сообщения
        // Добавьте логику для отображения сообщения
    }
    
    onUserJoined(user) {
        // Обработка присоединения пользователя
    }
    
    onUserLeft(userId) {
        // Обработка отключения пользователя
    }
    
    onUserTyping(userId) {
        // Обработка индикации набора текста
    }
    
    reconnect() {
        if (this.reconnectAttempts < this.maxReconnectAttempts) {
            this.reconnectAttempts++;
            console.log(`Попытка переподключения ${this.reconnectAttempts}/${this.maxReconnectAttempts}`);
            
            setTimeout(() => {
                this.connect();
            }, this.reconnectInterval);
        } else {
            console.error('Превышено максимальное количество попыток переподключения');
        }
    }
    
    disconnect() {
        if (this.ws) {
            this.ws.close();
        }
    }
}