'use client';
import { useEffect, useState } from 'react';
import ApiClient from '@/lib/api';
import { ShoppingBag, FileText } from 'lucide-react';

const statusLabels = { pending: 'Bekliyor', preparing: 'Hazırlanıyor', ready: 'Hazır', delivered: 'Teslim', cancelled: 'İptal' };
const statusColors = { pending: 'badge-warning', preparing: 'badge-info', ready: 'badge-success', delivered: 'badge-success', cancelled: 'badge-danger' };

export default function OrdersPage() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);
  async function load() {
    try { setOrders(await ApiClient.getOrders()); } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white">Siparişler</h1>
        <p className="text-dark-400 mt-1">Sipariş takibi ve fatura oluşturma</p>
      </div>
      <div className="glass-card overflow-hidden">
        {loading ? (
          <div className="flex items-center justify-center h-32">
            <div className="w-6 h-6 border-2 border-nexora-500/30 border-t-nexora-500 rounded-full animate-spin" />
          </div>
        ) : orders.length === 0 ? (
          <p className="text-dark-500 text-sm text-center py-12">Sipariş bulunamadı</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="text-left text-xs text-dark-500 uppercase tracking-wider border-b border-dark-700/50">
                  <th className="p-4">ID</th><th className="p-4">Müşteri</th><th className="p-4">Toplam</th>
                  <th className="p-4">Durum</th><th className="p-4">Tarih</th><th className="p-4">Fatura</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-dark-800/50">
                {orders.map(o => (
                  <tr key={o.id} className="hover:bg-dark-800/30 transition-colors">
                    <td className="p-4 text-sm text-dark-400">#{o.id}</td>
                    <td className="p-4 text-sm text-dark-200">#{o.customer_id}</td>
                    <td className="p-4 text-sm text-emerald-400 font-medium">{o.total?.toLocaleString('tr-TR')} ₺</td>
                    <td className="p-4"><span className={statusColors[o.status] || 'badge-info'}>{statusLabels[o.status] || o.status}</span></td>
                    <td className="p-4 text-sm text-dark-400">{new Date(o.created_at).toLocaleDateString('tr-TR')}</td>
                    <td className="p-4">
                      <a href={`http://localhost:8000/api/orders/${o.id}/invoice`} target="_blank"
                        className="text-nexora-400 hover:text-nexora-300 transition-colors flex items-center gap-1 text-sm">
                        <FileText className="w-4 h-4" /> PDF
                      </a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
