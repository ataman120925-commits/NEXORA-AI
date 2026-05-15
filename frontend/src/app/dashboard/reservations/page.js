'use client';
import { useEffect, useState } from 'react';
import ApiClient from '@/lib/api';
import { Calendar, Plus, Check, X, Clock } from 'lucide-react';

const statusColors = {
  pending: 'badge-warning', confirmed: 'badge-info', completed: 'badge-success',
  cancelled: 'badge-danger', no_show: 'badge-danger',
};
const statusLabels = {
  pending: 'Bekliyor', confirmed: 'Onaylı', completed: 'Tamamlandı',
  cancelled: 'İptal', no_show: 'Gelmedi',
};

export default function ReservationsPage() {
  const [reservations, setReservations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('');

  useEffect(() => { load(); }, [filter]);

  async function load() {
    setLoading(true);
    try {
      const data = await ApiClient.getReservations(filter ? `status=${filter}` : '');
      setReservations(data);
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white">Rezervasyonlar</h1>
          <p className="text-dark-400 mt-1">Randevu ve rezervasyon yönetimi</p>
        </div>
      </div>

      {/* Filters */}
      <div className="flex gap-2 flex-wrap">
        {['', 'pending', 'confirmed', 'completed', 'cancelled'].map(s => (
          <button key={s} onClick={() => setFilter(s)}
            className={`px-4 py-2 rounded-xl text-sm transition-all ${filter === s ? 'bg-nexora-600 text-white' : 'bg-dark-800 text-dark-400 hover:bg-dark-700'}`}>
            {s ? statusLabels[s] : 'Tümü'}
          </button>
        ))}
      </div>

      {/* Table */}
      <div className="glass-card overflow-hidden">
        {loading ? (
          <div className="flex items-center justify-center h-32">
            <div className="w-6 h-6 border-2 border-nexora-500/30 border-t-nexora-500 rounded-full animate-spin" />
          </div>
        ) : reservations.length === 0 ? (
          <p className="text-dark-500 text-sm text-center py-12">Rezervasyon bulunamadı</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="text-left text-xs text-dark-500 uppercase tracking-wider border-b border-dark-700/50">
                  <th className="p-4">ID</th>
                  <th className="p-4">Tarih</th>
                  <th className="p-4">Müşteri</th>
                  <th className="p-4">Durum</th>
                  <th className="p-4">Kaynak</th>
                  <th className="p-4">Notlar</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-dark-800/50">
                {reservations.map(r => (
                  <tr key={r.id} className="hover:bg-dark-800/30 transition-colors">
                    <td className="p-4 text-sm text-dark-400">#{r.id}</td>
                    <td className="p-4">
                      <div className="flex items-center gap-2">
                        <Calendar className="w-4 h-4 text-nexora-400" />
                        <span className="text-sm text-white">{new Date(r.reservation_date).toLocaleString('tr-TR')}</span>
                      </div>
                    </td>
                    <td className="p-4 text-sm text-dark-200">#{r.customer_id}</td>
                    <td className="p-4"><span className={statusColors[r.status] || 'badge-info'}>{statusLabels[r.status] || r.status}</span></td>
                    <td className="p-4 text-sm text-dark-400">{r.source}</td>
                    <td className="p-4 text-sm text-dark-500 truncate max-w-[200px]">{r.notes || '-'}</td>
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
