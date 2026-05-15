'use client';
import { useEffect, useState } from 'react';
import ApiClient from '@/lib/api';
import { UsersRound, Shield, Mail } from 'lucide-react';

const roleLabels = { super_admin: 'Süper Admin', admin: 'Admin', staff: 'Personel' };
const roleColors = { super_admin: 'badge-purple', admin: 'badge-info', staff: 'badge-success' };

export default function StaffPage() {
  const [staff, setStaff] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);
  async function load() {
    try { setStaff(await ApiClient.getStaff()); } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white">Personel</h1>
        <p className="text-dark-400 mt-1">Personel ve yetki yönetimi</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {loading ? (
          <div className="col-span-full flex justify-center py-12">
            <div className="w-6 h-6 border-2 border-nexora-500/30 border-t-nexora-500 rounded-full animate-spin" />
          </div>
        ) : staff.map(s => (
          <div key={s.id} className="glass-card-hover p-5">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-12 h-12 rounded-xl bg-nexora-500/20 flex items-center justify-center text-nexora-400 text-lg font-bold">
                {s.full_name?.[0] || 'U'}
              </div>
              <div className="flex-1 min-w-0">
                <p className="font-medium text-white truncate">{s.full_name}</p>
                <p className="text-xs text-dark-400 flex items-center gap-1">
                  <Mail className="w-3 h-3" />{s.email}
                </p>
              </div>
            </div>
            <div className="flex items-center justify-between">
              <span className={roleColors[s.role] || 'badge-info'}>
                <Shield className="w-3 h-3 inline mr-1" />{roleLabels[s.role] || s.role}
              </span>
              <span className={s.is_active ? 'badge-success' : 'badge-danger'}>{s.is_active ? 'Aktif' : 'Pasif'}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
