function setNotifDot(show) {
    const notifLink = document.querySelector('.sidebar a[href="notifications.html"]');
    if (!notifLink) return;

    notifLink.style.position = 'relative';
    let dot = notifLink.querySelector('.notif-red-dot');

    if (show) {
        if (!dot) {
            dot = document.createElement('span');
            dot.className = 'notif-red-dot';
            dot.style.cssText = `
                position: absolute;
                top: 10px;
                left: 30px;
                width: 10px;
                height: 10px;
                background-color: #e74c3c;
                border-radius: 50%;
                border: 1.5px solid #EBF5F0;
                pointer-events: none;
            `;
            notifLink.appendChild(dot);
        }
    } else if (dot) {
        dot.remove();
    }
}

async function refreshNotifDot() {
    const token = sessionStorage.getItem('access_token');
    if (!token) return;

    try {
        const res = await fetch('/api/notifications', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (!res.ok) return;

        const list = await res.json();
        const hasUnread = Array.isArray(list) && list.some(n => !n.is_read);
        setNotifDot(hasUnread);
    } catch (e) {
        console.error('Lỗi kiểm tra thông báo:', e);
    }
}

function initNotificationSocket() {
    const token = sessionStorage.getItem('access_token');
    if (!token) return;

    // Lấy user_id từ JWT token (trường sub)
    let userId = null;
    try {
        const payload = JSON.parse(atob(token.split('.')[1]));
        userId = payload.sub;
    } catch (e) {
        return;
    }
    if (!userId) return;

    const connectSocket = () => {
        const socket = io('');
        socket.on('connect', () => {
            socket.emit('join', { user_id: userId });
        });

        socket.on('new_notification', () => {
            // Hiện chấm đỏ ngay lập tức không cần reload
            setNotifDot(true);

            // Nếu đang mở sẵn trang notifications.html thì tự tải lại danh sách
            if (typeof fetchNotifications === 'function') {
                setTimeout(fetchNotifications, 300);
            }
        });
    };

    // Tự động nạp thư viện Socket.IO client nếu trang chưa có
    if (typeof io === 'undefined') {
        const script = document.createElement('script');
        script.src = 'https://cdn.socket.io/4.7.5/socket.io.min.js';
        script.onload = connectSocket;
        document.head.appendChild(script);
    } else {
        connectSocket();
    }
}

document.addEventListener('DOMContentLoaded', () => {
    refreshNotifDot();
    initNotificationSocket();
});