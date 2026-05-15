'use client';
import { useEffect, useState } from 'react';
import ApiClient from '@/lib/api';
import { BarChart3, TrendingUp, Users, Calendar } from 'lucide-react';

export default function AnalyticsPage() {
  const [stats, setStats] = useState(null);
  const [topCustomers, setTopCustomers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);
  async function load() {
    try {
      const [d, c] = await Promise.all([ApiClient.getDashboard(), ApiClient.getTopCustomers(10)]);
      setStats(d);
      setTopCustomers(c);
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }

  if (loading) return <div className="flex justify-center py-20"><div className="w-8 h-8 border-2 border-nexora-500/30 border-t-nexora-500 rounded-full animate-spin" /></div>;

  const o = stats?.overview || {};

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white">AI Analizler</h1>
        <p className="text-dark-400 mt-1">İşletme performans analizleri</p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: 'Toplam Gelir', value: `${(o.total_revenue || 0).toLocaleString('tr-TR')} ₺`, icon: TrendingUp, color: 'text-emerald-400 bg-emerald-500/15' },
          { label: 'Aylık Gelir', value: `${(o.monthly_revenue || 0).toLocaleString('tr-TR')} ₺`, icon: BarChart3, color: 'text-sky-400 bg-sky-500/15' },
          { label: 'Müşteri', value: o.total_customers || 0, icon: Users, color: 'text-nexora-400 bg-nexora-500/15' },
          { label: 'Rezervasyon', value: o.total_reservations || 0, icon: Calendar, color: 'text-amber-400 bg-amber-500/15' },
        ].map((k, i) => (
          <div key={i} className="stat-card">
            <div className={`w-10 h-10 rounded-xl flex items-center justify-center mb-3 ${k.color}`}>
              <k.icon className="w-5 h-5" />
            </div>
            <p className="text-2xl font-bold text-white">{k.value}</p>
            <p className="text-sm text-dark-400 mt-1">{k.label}</p>
          </div>
        ))}
      </div>

      {/* Revenue Chart */}
      <div className="glass-card p-6">
        <h3 className="text-lg font-semibold text-white mb-4">Haftalık Gelir Trendi</h3>
        <div className="flex items-end gap-2 h-40">
          {(stats?.daily_revenue || []).map((d, i) => {
            const max = Math.max(...(stats?.daily_revenue || []).map(x => x.revenue), 1);
            return (
              <div key={i} className="flex-1 flex flex-col items-center gap-2">
                <span className="text-xs text-dark-400">{d.revenue > 0 ? `${d.revenue.toLocaleString('tr-TR')}₺` : ''}</span>
                <div className="w-full rounded-t-lg nexora-gradient opacity-80 hover:opacity-100 transition-opacity"
                  style={{ height: `${Math.max((d.revenue / max) * 100, 4)}%` }} />
                <span className="text-xs text-dark-500">{d.day}</span>
              </div>
            );
          })}
        </div>
      </div>

      {/* Top Customers */}
      <div className="glass-card p-6">
        <h3 className="text-lg font-semibold text-white mb-4">En Değerli Müşteriler</h3>
        <div className="space-y-3">
          {topCustomers.map((c, i) => (
            <div key={c.id} className="flex items-center gap-4 p-3 rounded-xl hover:bg-dark-800/30 transition-colors">
              <span className="text-lg font-bold text-dark-600 w-8">{i + 1}</span>
              <div className="w-10 h-10 rounded-xl bg-nexora-500/15 flex items-center justify-center text-nexora-400 font-bold">
                {(c.name || '?')[0]}
              </div>
              <div className="flex-1"><p className="text-white font-medium">{c.name}</p><p className="text-xs text-dark-400">{c.visit_count} ziyaret</p></div>
              <p className="text-emerald-400 font-bold">{c.total_spent?.toLocaleString('tr-TR')} ₺</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
