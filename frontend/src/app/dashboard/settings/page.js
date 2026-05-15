'use client';
import { useEffect, useState } from 'react';
import ApiClient from '@/lib/api';
import { Settings as SettingsIcon, Building2, Save } from 'lucide-react';

export default function SettingsPage() {
  const [business, setBusiness] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');

  useEffect(() => { load(); }, []);
  async function load() {
    try {
      const list = await ApiClient.getBusiness();
      if (list.length > 0) setBusiness(list[0]);
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }

  async function handleSave(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await ApiClient.put(`/api/business/${business.id}`, business);
      setMessage('✅ Ayarlar kaydedildi!');
      setTimeout(() => setMessage(''), 3000);
    } catch (e) { setMessage('❌ Hata: ' + e.message); }
    finally { setSaving(false); }
  }

  if (loading) return <div className="flex justify-center py-20"><div className="w-8 h-8 border-2 border-nexora-500/30 border-t-nexora-500 rounded-full animate-spin" /></div>;

  return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h1 className="text-3xl font-bold text-white">Ayarlar</h1>
        <p className="text-dark-400 mt-1">İşletme ayarları</p>
      </div>

      {message && <div className="p-3 glass-card text-sm text-white">{message}</div>}

      {business && (
        <form onSubmit={handleSave} className="glass-card p-6 space-y-5">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-12 h-12 rounded-xl bg-nexora-500/15 flex items-center justify-center">
              <Building2 className="w-6 h-6 text-nexora-400" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-white">İşletme Bilgileri</h3>
              <p className="text-xs text-dark-400">Temel işletme ayarları</p>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-dark-300 mb-1.5">İşletme Adı</label>
            <input className="input-field" value={business.name || ''} onChange={e => setBusiness({ ...business, name: e.target.value })} />
          </div>
          <div>
            <label className="block text-sm font-medium text-dark-300 mb-1.5">Tür</label>
            <select className="input-field" value={business.type || 'general'} onChange={e => setBusiness({ ...business, type: e.target.value })}>
              <option value="general">Genel</option>
              <option value="restoran">Restoran</option>
              <option value="kuafor">Kuaför</option>
              <option value="oto_yikama">Oto Yıkama</option>
              <option value="ajans">Ajans</option>
              <option value="tatil">Tatil</option>
              <option value="danismanlik">Danışmanlık</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-dark-300 mb-1.5">Telefon</label>
            <input className="input-field" value={business.phone || ''} onChange={e => setBusiness({ ...business, phone: e.target.value })} />
          </div>
          <div>
            <label className="block text-sm font-medium text-dark-300 mb-1.5">Adres</label>
            <textarea className="input-field" rows={2} value={business.address || ''} onChange={e => setBusiness({ ...business, address: e.target.value })} />
          </div>
          <div>
            <label className="block text-sm font-medium text-dark-300 mb-1.5">Karşılama Mesajı (WhatsApp)</label>
            <textarea className="input-field" rows={3} value={business.welcome_message || ''} onChange={e => setBusiness({ ...business, welcome_message: e.target.value })} />
          </div>

          <button type="submit" disabled={saving} className="btn-primary flex items-center gap-2">
            <Save className="w-4 h-4" /> {saving ? 'Kaydediliyor...' : 'Kaydet'}
          </button>
        </form>
      )}
    </div>
  );
}
