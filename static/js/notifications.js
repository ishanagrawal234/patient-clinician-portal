/**
 * PCP Notification Polling
 * Polls the server every N seconds for unread notification count.
 * Updates the badge on the notification bell.
 */

document.addEventListener('DOMContentLoaded', () => {
    const POLL_INTERVAL = 20000; // 20 seconds
    const badge = document.getElementById('notification-count');
    const bell = document.getElementById('notification-bell');

    if (!bell) return;

    function updateNotificationCount() {
        fetch('/notifications/unread-count/', {
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
            },
        })
        .then(response => response.json())
        .then(data => {
            const count = data.count || 0;

            if (count > 0) {
                if (badge) {
                    badge.textContent = count > 99 ? '99+' : count;
                    badge.style.display = 'flex';
                } else {
                    // Create badge if it doesn't exist
                    const newBadge = document.createElement('span');
                    newBadge.className = 'notification-badge';
                    newBadge.id = 'notification-count';
                    newBadge.textContent = count > 99 ? '99+' : count;
                    bell.appendChild(newBadge);
                }
            } else {
                if (badge) {
                    badge.style.display = 'none';
                }
            }
        })
        .catch(err => {
            // Silently fail — don't spam console on network errors
        });
    }

    // Poll periodically
    setInterval(updateNotificationCount, POLL_INTERVAL);
});
