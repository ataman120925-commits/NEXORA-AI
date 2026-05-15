'use client';
import { useEffect, useState } from 'react';
import ApiClient from '@/lib/api';
import { Users, Search, Phone, Tag } from 'lucide-react';

export default function CustomersPage() {
  const [customers, setCustomers] = useState([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);

  async function load(q = '') {
    setLoading(true);
    try { setCustomers(await ApiClient.getCustomers(q)); } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }

  function handleSearch(e) {
    e.preventDefault();
    load(search);
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white">Müşteriler</h1>
          <p className="text-dark-400 mt-1">WhatsApp müşteri yönetimi</p>
        </div>
      </div>

      <form onSubmit={handleSearch} className="relative max-w-md">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-dark-500" />
        <input className="input-field pl-10" placeholder="İsim veya numara ile ara..."
          value={search} onChange={e => setSearch(e.target.value)} />
      </form>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {loading ? (
          <div className="col-span-full flex justify-center py-12">
            <div className="w-6 h-6 border-2 border-nexora-500/30 border-t-nexora-500 rounded-full animate-spin" />
          </div>
        ) : customers.length === 0 ? (
          <p className="col-span-full text-dark-500 text-sm text-center py-12">Müşteri bulunamadı</p>
        ) : customers.map(c => (
          <div key={c.id} className="glass-card-hover p-5">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-12 h-12 rounded-xl bg-nexora-500/15 flex items-center justify-center text-nexora-400 text-lg font-bold">
                {(c.name || c.whatsapp_number || '?')[0]}
              </div>
              <div className="flex-1 min-w-0">
                <p className="font-medium text-white truncate">{c.name || 'İsimsiz'}</p>
                <p className="text-xs text-dark-400 flex items-center gap-1">
                  <Phone className="w-3 h-3" />{c.whatsapp_number}
                </p>
              </div>
              {c.is_blocked && <span className="badge-danger">Engelli</span>}
            </div>
            <div className="grid grid-cols-2 gap-3 text-center">
              <div className="p-2 rounded-lg bg-dark-800/50">
                <p className="text-lg font-bold text-emerald-400">{(c.total_spent / 100).toLocaleString('tr-TR')} ₺</p>
                <p className="text-[10px] text-dark-500">Harcama</p>
              </div>
              <div className="p-2 rounded-lg bg-dark-800/50">
                <p className="text-lg font-bold text-sky-400">{c.visit_count}</p>
                <p className="text-[10px] text-dark-500">Ziyaret</p>
              </div>
            </div>
            {c.tags && c.tags.length > 0 && (
              <div className="flex gap-1.5 mt-3 flex-wrap">
                {c.tags.map(t => <span key={t} className="badge-purple text-[10px]">{t}</span>)}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
