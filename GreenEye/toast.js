(function initToastSystem() {
    if (document.getElementById('greeneye-toast-style')) return;

    const style = document.createElement('style');
    style.id = 'greeneye-toast-style';
    style.textContent = `
        .ge-toast-overlay {
            position: fixed;
            inset: 0;
            background: rgba(0, 0, 0, 0.25);
            display: flex;
            justify-content: center;
            align-items: center;
            z-index: 9999;
            opacity: 0;
            transition: opacity 0.2s ease;
            padding: 20px;
        }
        .ge-toast-overlay.show {
            opacity: 1;
        }
        .ge-toast-box {
            background-color: #E8F3EC;
            color: #111111;
            border-radius: 20px;
            padding: 28px 42px;
            min-width: 280px;
            max-width: 90vw;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.14);
            transform: scale(0.92);
            transition: transform 0.2s ease;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        .ge-toast-overlay.show .ge-toast-box {
            transform: scale(1);
        }
        .ge-toast-box.error {
            background-color: #FDECEA;
            color: #842029;
        }
        .ge-toast-icon {
            display: block;
            margin: 0 auto 14px auto;
            width: 38px;
            height: 38px;
        }
        .ge-toast-msg {
            font-size: 18px;
            font-weight: 500;
            line-height: 1.45;
        }
    `;
    document.head.appendChild(style);
})();

/**
 * Hiển thị popup thông báo kiểu GreenEye
 * @param {string} message - Nội dung thông báo
 * @param {'success'|'error'} type - Loại thông báo (mặc định 'success')
 * @param {string|null} redirectUrl - Link tự chuyển trang sau khi đóng (tùy chọn)
 * @param {number|null} duration - Thời gian hiển thị (ms), mặc định 1500ms (success) / 2200ms (error)
 */
function showToast(message, type = 'success', redirectUrl = null, duration = null) {
    // Xóa toast cũ nếu đang mở
    const existing = document.querySelector('.ge-toast-overlay');
    if (existing) existing.remove();

    const overlay = document.createElement('div');
    overlay.className = 'ge-toast-overlay';

    const iconSvg = type === 'error'
        ? `<svg class="ge-toast-icon" viewBox="0 0 24 24" fill="none" stroke="#b02a37" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
               <line x1="18" y1="6" x2="6" y2="18"></line>
               <line x1="6" y1="6" x2="18" y2="18"></line>
           </svg>`
        : `<svg class="ge-toast-icon" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
               <polyline points="20 6 9 17 4 12"></polyline>
           </svg>`;

    overlay.innerHTML = `
        <div class="ge-toast-box ${type === 'error' ? 'error' : ''}">
            ${iconSvg}
            <div class="ge-toast-msg">${message}</div>
        </div>
    `;

    document.body.appendChild(overlay);
    requestAnimationFrame(() => overlay.classList.add('show'));

    let closed = false;
    const closeAndRedirect = () => {
        if (closed) return;
        closed = true;
        overlay.classList.remove('show');
        setTimeout(() => {
            overlay.remove();
            if (redirectUrl) window.location.href = redirectUrl;
        }, 200);
    };

    // Cho phép nhấn ra ngoài để đóng sớm
    overlay.addEventListener('click', closeAndRedirect);

    const time = duration !== null ? duration : (type === 'error' ? 2200 : 1500);
    setTimeout(closeAndRedirect, time);
}