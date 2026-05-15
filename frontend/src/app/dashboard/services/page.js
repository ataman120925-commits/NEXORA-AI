'use client';
import { useEffect, useState } from 'react';
import ApiClient from '@/lib/api';
import { Briefcase, Clock, DollarSign, Plus } from 'lucide-react';

export default function ServicesPage() {
  const [services, setServices] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);
  async function load() {
    try { setServices(await ApiClient.getServices()); } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white">Hizmetler</h1>
          <p className="text-dark-400 mt-1">Hizmet ve ürün yönetimi</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {loading ? (
          <div className="col-span-full flex justify-center py-12">
            <div className="w-6 h-6 border-2 border-nexora-500/30 border-t-nexora-500 rounded-full animate-spin" />
          </div>
        ) : services.length === 0 ? (
          <p className="col-span-full text-dark-500 text-sm text-center py-12">Hizmet bulunamadı</p>
        ) : services.map(s => (
          <div key={s.id} className="glass-card-hover p-5">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-3">
                <div className="w-11 h-11 rounded-xl bg-nexora-500/15 flex items-center justify-center">
                  <Briefcase className="w-5 h-5 text-nexora-400" />
                </div>
                <div>
                  <p className="font-medium text-white">{s.name}</p>
                  {s.category && <span className="text-xs text-dark-500">{s.category}</span>}
                </div>
              </div>
              <span className={s.is_active ? 'badge-success' : 'badge-danger'}>{s.is_active ? 'Aktif' : 'Pasif'}</span>
            </div>
            {s.description && <p className="text-sm text-dark-400 mb-3 line-clamp-2">{s.description}</p>}
            <div className="flex items-center gap-4 text-sm">
              <span className="flex items-center gap-1 text-emerald-400">
                <DollarSign className="w-4 h-4" />{s.price} {s.currency}
              </span>
              <span className="flex items-center gap-1 text-dark-400">
                <Clock className="w-4 h-4" />{s.duration_minutes} dk
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
