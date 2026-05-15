'use client';
import { useState } from 'react';
import { useRouter } from 'next/navigation';
import ApiClient from '@/lib/api';

export default function LoginPage() {
  const router = useRouter();
  const [isSetup, setIsSetup] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [form, setForm] = useState({ email: '', password: '', full_name: '', business_name: '' });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      let result;
      if (isSetup) {
        result = await ApiClient.setup({
          business_name: form.business_name,
          email: form.email,
          password: form.password,
          full_name: form.full_name,
        });
      } else {
        result = await ApiClient.login(form.email, form.password);
      }
      ApiClient.setToken(result.access_token);
      ApiClient.setUser(result.user);
      router.push('/dashboard');
    } catch (err) {
      setError(err.message || 'Bir hata oluştu');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-dark-950 relative overflow-hidden">
      {/* Background Effects */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute -top-40 -right-40 w-96 h-96 bg-nexora-600/20 rounded-full blur-3xl animate-pulse-soft" />
        <div className="absolute -bottom-40 -left-40 w-96 h-96 bg-indigo-600/15 rounded-full blur-3xl animate-pulse-soft" style={{ animationDelay: '1s' }} />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-nexora-500/5 rounded-full blur-3xl" />
      </div>

      <div className="relative z-10 w-full max-w-md px-6">
        {/* Logo */}
        <div className="text-center mb-10">
          <div className="inline-flex items-center justify-center w-20 h-20 rounded-2xl nexora-gradient nexora-glow mb-6">
            <span className="text-3xl font-black text-white">N</span>
          </div>
          <h1 className="text-4xl font-black text-white tracking-tight">NEXORA</h1>
          <p className="text-dark-400 mt-2 text-sm">WhatsApp destekli akıllı işletme otomasyon sistemi</p>
        </div>

        {/* Form Card */}
        <div className="glass-card p-8 nexora-glow">
          <h2 className="text-xl font-bold text-white mb-6">
            {isSetup ? '🚀 Sistem Kurulumu' : '👋 Giriş Yap'}
          </h2>

          {error && (
            <div className="mb-4 p-3 bg-red-500/10 border border-red-500/20 rounded-xl text-red-400 text-sm">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {isSetup && (
              <>
                <div>
                  <label className="block text-sm font-medium text-dark-300 mb-1.5">İşletme Adı</label>
                  <input type="text" className="input-field" placeholder="Örn: Güzellik Salonu" required
                    value={form.business_name} onChange={e => setForm({ ...form, business_name: e.target.value })} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-dark-300 mb-1.5">Ad Soyad</label>
                  <input type="text" className="input-field" placeholder="Adınız Soyadınız" required
                    value={form.full_name} onChange={e => setForm({ ...form, full_name: e.target.value })} />
                </div>
              </>
            )}
            <div>
              <label className="block text-sm font-medium text-dark-300 mb-1.5">E-posta</label>
              <input type="email" className="input-field" placeholder="admin@nexora.com" required
                value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} />
            </div>
            <div>
              <label className="block text-sm font-medium text-dark-300 mb-1.5">Şifre</label>
              <input type="password" className="input-field" placeholder="••••••••" required minLength={4}
                value={form.password} onChange={e => setForm({ ...form, password: e.target.value })} />
            </div>

            <button type="submit" disabled={loading}
              className="btn-primary w-full flex items-center justify-center gap-2 mt-6 disabled:opacity-50">
              {loading ? (
                <span className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              ) : isSetup ? '🚀 Sistemi Kur' : '🔑 Giriş Yap'}
            </button>
          </form>

          <div className="mt-6 text-center">
            <button onClick={() => { setIsSetup(!isSetup); setError(''); }}
              className="text-sm text-nexora-400 hover:text-nexora-300 transition-colors">
              {isSetup ? '← Giriş yap sayfasına dön' : 'İlk kez mi kuruyorsunuz? Sistem kurulumu →'}
            </button>
          </div>
        </div>

        <p className="text-center text-dark-600 text-xs mt-8">
          NEXORA v1.0 — WhatsApp AI Otomasyon
        </p>
      </div>
    </div>
  );
}
