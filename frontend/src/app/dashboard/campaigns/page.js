'use client';
import { useEffect, useState } from 'react';
import ApiClient from '@/lib/api';
import { Send, Plus, Users, Target, Rocket, Clock, CheckCircle, XCircle } from 'lucide-react';

export default function CampaignsPage() {
  const [campaigns, setCampaigns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [newCampaign, setNewCampaign] = useState({ name: '', content: '', target_tags: [] });
  const [availableTags] = useState(['VIP', 'Yeni Müşteri', 'Pasif', 'Sık Gelen']);

  useEffect(() => { load(); }, []);
  async function load() {
    try { setCampaigns(await ApiClient.getCampaigns()); } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }

  async function handleCreate(e) {
    e.preventDefault();
    try {
      await ApiClient.createCampaign(newCampaign);
      setShowModal(false);
      load();
    } catch (e) { alert(e.message); }
  }

  async function handleSend(id) {
    if (!confirm('Kampanya gönderimi başlatılsın mı?')) return;
    try {
      await ApiClient.sendCampaign(id);
      load();
    } catch (e) { alert(e.message); }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white">Kampanyalar</h1>
          <p className="text-dark-400 mt-1">Müşterilerinize toplu WhatsApp mesajları gönderin</p>
        </div>
        <button onClick={() => setShowModal(true)} className="btn-primary flex items-center gap-2">
          <Plus className="w-5 h-5" /> Yeni Kampanya
        </button>
      </div>

      <div className="grid grid-cols-1 gap-4">
        {loading ? (
          <div className="flex justify-center py-12"><div className="w-6 h-6 border-2 border-nexora-500/30 border-t-nexora-500 rounded-full animate-spin" /></div>
        ) : campaigns.length === 0 ? (
          <div className="glass-card p-12 text-center">
            <Rocket className="w-16 h-16 mx-auto mb-4 text-dark-700" />
            <p className="text-dark-400">Henüz kampanya oluşturulmamış</p>
          </div>
        ) : campaigns.map(c => (
          <div key={c.id} className="glass-card p-6 flex flex-col md:flex-row md:items-center gap-6">
            <div className="flex-1">
              <div className="flex items-center gap-3 mb-2">
                <h3 className="text-lg font-semibold text-white">{c.name}</h3>
                <span className={`badge ${
                  c.status === 'completed' ? 'badge-success' : 
                  c.status === 'sending' ? 'badge-info' : 'badge-warning'
                }`}>
                  {c.status === 'draft' ? 'Taslak' : c.status === 'sending' ? 'Gönderiliyor' : 'Tamamlandı'}
                </span>
              </div>
              <p className="text-sm text-dark-400 line-clamp-2 mb-3">{c.content}</p>
              <div className="flex flex-wrap gap-2">
                {c.target_tags?.map(t => (
                  <span key={t} className="flex items-center gap-1 text-[10px] bg-dark-700 text-dark-300 px-2 py-0.5 rounded-full">
                    <Target className="w-3 h-3" /> {t}
                  </span>
                ))}
              </div>
            </div>

            <div className="flex flex-row md:flex-col items-center md:items-end gap-4 border-t md:border-t-0 md:border-l border-dark-700/50 pt-4 md:pt-0 md:pl-6">
              <div className="text-right">
                <p className="text-xs text-dark-500">Gönderilen</p>
                <p className="text-xl font-bold text-white">{c.sent_count}</p>
              </div>
              {c.status === 'draft' && (
                <button onClick={() => handleSend(c.id)} className="btn-primary py-2 px-4 text-sm flex items-center gap-2">
                  <Send className="w-4 h-4" /> Gönder
                </button>
              )}
              {c.status === 'sending' && (
                <div className="flex items-center gap-2 text-nexora-400 text-sm animate-pulse">
                  <Clock className="w-4 h-4" /> İşleniyor...
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Create Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-fade-in">
          <div className="glass-card w-full max-w-lg p-8 nexora-glow relative animate-slide-up">
            <button onClick={() => setShowModal(false)} className="absolute top-4 right-4 text-dark-400 hover:text-white">
              <XCircle className="w-6 h-6" />
            </button>
            <h2 className="text-2xl font-bold text-white mb-6">Yeni Kampanya</h2>
            <form onSubmit={handleCreate} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-dark-300 mb-1.5">Kampanya Adı</label>
                <input className="input-field" required placeholder="Örn: Hafta Sonu İndirimi"
                  value={newCampaign.name} onChange={e => setNewCampaign({ ...newCampaign, name: e.target.value })} />
              </div>
              <div>
                <label className="block text-sm font-medium text-dark-300 mb-1.5">Mesaj İçeriği</label>
                <textarea className="input-field" rows={4} required placeholder="Müşterilere gidecek mesaj..."
                  value={newCampaign.content} onChange={e => setNewCampaign({ ...newCampaign, content: e.target.value })} />
              </div>
              <div>
                <label className="block text-sm font-medium text-dark-300 mb-1.5">Hedef Kitle (Etiketler)</label>
                <div className="flex flex-wrap gap-2">
                  {availableTags.map(tag => (
                    <button key={tag} type="button"
                      onClick={() => {
                        const tags = newCampaign.target_tags.includes(tag)
                          ? newCampaign.target_tags.filter(t => t !== tag)
                          : [...newCampaign.target_tags, tag];
                        setNewCampaign({ ...newCampaign, target_tags: tags });
                      }}
                      className={`px-3 py-1.5 rounded-xl text-xs transition-all ${
                        newCampaign.target_tags.includes(tag) ? 'bg-nexora-600 text-white' : 'bg-dark-800 text-dark-400'
                      }`}>
                      {tag}
                    </button>
                  ))}
                </div>
              </div>
              <button type="submit" className="btn-primary w-full mt-6 flex items-center justify-center gap-2">
                <Rocket className="w-5 h-5" /> Kampanyayı Oluştur
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
