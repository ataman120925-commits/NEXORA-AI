'use client';
import { useEffect, useState } from 'react';
import ApiClient from '@/lib/api';
import { Users, Calendar, ShoppingBag, MessageSquare, TrendingUp, DollarSign, Clock, AlertCircle } from 'lucide-react';

function StatCard({ icon: Icon, label, value, subValue, color, delay }) {
  return (
    <div className="stat-card animate-slide-up" style={{ animationDelay: `${delay}ms` }}>
      <div className="flex items-start justify-between mb-4">
        <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${color}`}>
          <Icon className="w-6 h-6" />
        </div>
        {subValue && <span className="text-xs text-dark-400">{subValue}</span>}
      </div>
      <p className="text-2xl font-bold text-white">{value}</p>
      <p className="text-sm text-dark-400 mt-1">{label}</p>
    </div>
  );
}

function MiniChart({ data }) {
  if (!data || data.length === 0) return null;
  const max = Math.max(...data.map(d => d.revenue), 1);
  return (
    <div className="flex items-end gap-1.5 h-24">
      {data.map((d, i) => (
        <div key={i} className="flex-1 flex flex-col items-center gap-1">
          <div className="w-full rounded-t-md bg-nexora-500/80 transition-all duration-500 hover:bg-nexora-400"
            style={{ height: `${Math.max((d.revenue / max) * 100, 4)}%`, animationDelay: `${i * 100}ms` }} />
          <span className="text-[10px] text-dark-500">{d.day}</span>
        </div>
      ))}
    </div>
  );
}

export default function DashboardPage() {
  const [stats, setStats] = useState(null);
  const [topCustomers, setTopCustomers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  async function loadData() {
    try {
      const [dashboard, customers] = await Promise.all([
        ApiClient.getDashboard().catch(() => null),
        ApiClient.getTopCustomers(5).catch(() => []),
      ]);
      setStats(dashboard);
      setTopCustomers(customers);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }

  if (loading) return (
    <div className="flex items-center justify-center h-64">
      <div className="w-8 h-8 border-2 border-nexora-500/30 border-t-nexora-500 rounded-full animate-spin" />
    </div>
  );

  const o = stats?.overview || {};
  const t = stats?.today || {};
  const p = stats?.pending || {};

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="animate-fade-in">
        <h1 className="text-3xl font-bold text-white">Dashboard</h1>
        <p className="text-dark-400 mt-1">İşletmenizin genel durumu</p>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard icon={Users} label="Toplam Müşteri" value={o.total_customers || 0} color="bg-sky-500/15 text-sky-400" delay={0} />
        <StatCard icon={Calendar} label="Toplam Rezervasyon" value={o.total_reservations || 0} subValue={`Bugün: ${t.reservations || 0}`} color="bg-emerald-500/15 text-emerald-400" delay={50} />
        <StatCard icon={ShoppingBag} label="Toplam Sipariş" value={o.total_orders || 0} subValue={`Bugün: ${t.orders || 0}`} color="bg-amber-500/15 text-amber-400" delay={100} />
        <StatCard icon={MessageSquare} label="Konuşmalar" value={o.total_conversations || 0} color="bg-nexora-500/15 text-nexora-400" delay={150} />
      </div>

      {/* Revenue + Pending Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Revenue Chart */}
        <div className="lg:col-span-2 glass-card p-6 animate-slide-up" style={{ animationDelay: '200ms' }}>
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="text-lg font-semibold text-white">Gelir Özeti</h3>
              <p className="text-dark-400 text-sm">Son 7 gün</p>
            </div>
            <div className="text-right">
              <p className="text-2xl font-bold text-white">{(o.monthly_revenue || 0).toLocaleString('tr-TR')} ₺</p>
              <p className="text-xs text-dark-400">Aylık gelir</p>
            </div>
          </div>
          <MiniChart data={stats?.daily_revenue} />
          <div className="grid grid-cols-2 gap-4 mt-6 pt-4 border-t border-dark-700/50">
            <div>
              <p className="text-xs text-dark-500">Haftalık</p>
              <p className="text-lg font-bold text-emerald-400">{(o.weekly_revenue || 0).toLocaleString('tr-TR')} ₺</p>
            </div>
            <div>
              <p className="text-xs text-dark-500">Toplam</p>
              <p className="text-lg font-bold text-nexora-400">{(o.total_revenue || 0).toLocaleString('tr-TR')} ₺</p>
            </div>
          </div>
        </div>

        {/* Pending */}
        <div className="glass-card p-6 animate-slide-up" style={{ animationDelay: '250ms' }}>
          <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <Clock className="w-5 h-5 text-amber-400" /> Bekleyenler
          </h3>
          <div className="space-y-4">
            <div className="flex items-center justify-between p-4 rounded-xl bg-amber-500/5 border border-amber-500/10">
              <div className="flex items-center gap-3">
                <Calendar className="w-5 h-5 text-amber-400" />
                <span className="text-sm text-dark-200">Rezervasyonlar</span>
              </div>
              <span className="text-xl font-bold text-amber-400">{p.reservations || 0}</span>
            </div>
            <div className="flex items-center justify-between p-4 rounded-xl bg-sky-500/5 border border-sky-500/10">
              <div className="flex items-center gap-3">
                <ShoppingBag className="w-5 h-5 text-sky-400" />
                <span className="text-sm text-dark-200">Siparişler</span>
              </div>
              <span className="text-xl font-bold text-sky-400">{p.orders || 0}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Top Customers */}
      <div className="glass-card p-6 animate-slide-up" style={{ animationDelay: '300ms' }}>
        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <TrendingUp className="w-5 h-5 text-nexora-400" /> En İyi Müşteriler
        </h3>
        {topCustomers.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="text-left text-xs text-dark-500 uppercase tracking-wider">
                  <th className="pb-3 pr-4">#</th>
                  <th className="pb-3 pr-4">Müşteri</th>
                  <th className="pb-3 pr-4">Harcama</th>
                  <th className="pb-3">Ziyaret</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-dark-800/50">
                {topCustomers.map((c, i) => (
                  <tr key={c.id} className="hover:bg-dark-800/30 transition-colors">
                    <td className="py-3 pr-4 text-dark-500 text-sm">{i + 1}</td>
                    <td className="py-3 pr-4">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-lg bg-nexora-500/20 flex items-center justify-center text-nexora-400 text-xs font-bold">
                          {(c.name || '?')[0]}
                        </div>
                        <div>
                          <p className="text-sm text-white font-medium">{c.name}</p>
                          <p className="text-xs text-dark-500">{c.phone}</p>
                        </div>
                      </div>
                    </td>
                    <td className="py-3 pr-4 text-sm text-emerald-400 font-medium">{c.total_spent?.toLocaleString('tr-TR')} ₺</td>
                    <td className="py-3 text-sm text-dark-300">{c.visit_count} kez</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-dark-500 text-sm text-center py-8">Henüz müşteri verisi yok</p>
        )}
      </div>
    </div>
  );
}
