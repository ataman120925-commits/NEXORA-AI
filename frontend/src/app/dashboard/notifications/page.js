'use client';
import { useEffect, useState } from 'react';
import ApiClient from '@/lib/api';
import { Bell, Send } from 'lucide-react';

const typeLabels = { reservation_reminder: 'Randevu', payment_reminder: 'Ödeme', campaign: 'Kampanya', order_update: 'Sipariş', custom: 'Özel' };
const statusColors = { pending: 'badge-warning', sent: 'badge-success', failed: 'badge-danger', delivered: 'badge-info' };

export default function NotificationsPage() {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);
  async function load() {
    try { setNotifications(await ApiClient.getNotifications()); } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white">Bildirimler</h1>
        <p className="text-dark-400 mt-1">Bildirim ve kampanya yönetimi</p>
      </div>

      <div className="glass-card overflow-hidden">
        {loading ? (
          <div className="flex justify-center py-12"><div className="w-6 h-6 border-2 border-nexora-500/30 border-t-nexora-500 rounded-full animate-spin" /></div>
        ) : notifications.length === 0 ? (
          <div className="text-center py-12">
            <Bell className="w-12 h-12 mx-auto mb-3 text-dark-600" />
            <p className="text-dark-500">Henüz bildirim yok</p>
          </div>
        ) : (
          <div className="divide-y divide-dark-800/50">
            {notifications.map(n => (
              <div key={n.id} className="p-4 hover:bg-dark-800/30 transition-colors flex items-start gap-4">
                <div className="w-10 h-10 rounded-xl bg-nexora-500/15 flex items-center justify-center flex-shrink-0">
                  <Send className="w-5 h-5 text-nexora-400" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="badge-purple text-[10px]">{typeLabels[n.type] || n.type}</span>
                    <span className={`${statusColors[n.status] || 'badge-info'} text-[10px]`}>{n.status}</span>
                  </div>
                  {n.title && <p className="text-sm font-medium text-white">{n.title}</p>}
                  <p className="text-sm text-dark-300 mt-0.5">{n.content}</p>
                  <p className="text-xs text-dark-500 mt-1">{new Date(n.created_at).toLocaleString('tr-TR')}</p>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
