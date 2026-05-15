'use client';
import { useEffect, useState } from 'react';
import ApiClient from '@/lib/api';
import { MessageSquare, Bot, User, Search, Send, Sparkles, Zap, ShieldAlert, Mic, MicOff } from 'lucide-react';

export default function ConversationsPage() {
  const [conversations, setConversations] = useState([]);
  const [selected, setSelected] = useState(null);
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [suggestions, setSuggestions] = useState([]);
  const [replyText, setReplyText] = useState('');
  const [sending, setSending] = useState(false);
  const [isListening, setIsListening] = useState(false);

  // Speech Recognition setup
  const startListening = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) return alert('Tarayıcınız ses desteği sunmuyor');
    
    const recognition = new SpeechRecognition();
    recognition.lang = 'tr-TR';
    recognition.onstart = () => setIsListening(true);
    recognition.onend = () => setIsListening(false);
    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      setReplyText(prev => prev + ' ' + transcript);
    };
    recognition.start();
  };

  useEffect(() => { loadConversations(); }, []);

  async function loadConversations() {
    try {
      const data = await ApiClient.getConversations();
      setConversations(data);
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }

  async function loadDetail(id) {
    setSelected(id);
    setSuggestions([]);
    try {
      const data = await ApiClient.getConversation(id);
      setDetail(data);
      // Load AI suggestions if AI is not active (manual mode)
      if (!data.is_ai_active) {
        const suggData = await ApiClient.get(`/api/conversations/${id}/suggestions`);
        setSuggestions(suggData.suggestions || []);
      }
    } catch (e) { console.error(e); }
  }

  async function handleSend(textOverride = null) {
    const content = textOverride || replyText;
    if (!content.trim()) return;
    setSending(true);
    try {
      await ApiClient.post(`/api/conversations/${selected}/send`, {
        customer_id: detail.customer_id,
        content: content
      });
      setReplyText('');
      loadDetail(selected);
    } catch (e) { alert(e.message); }
    finally { setSending(false); }
  }

  async function toggleAI() {
    try {
      const newVal = !detail.is_ai_active;
      await ApiClient.put(`/api/conversations/${selected}/toggle-ai`, { is_ai_active: newVal });
      loadDetail(selected);
    } catch (e) { alert(e.message); }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white">Konuşmalar</h1>
        <p className="text-dark-400 mt-1">Müşteri mesajlarını yönetin ve AI asistanını denetleyin</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 h-[calc(100vh-220px)]">
        {/* Conversation List */}
        <div className="glass-card overflow-hidden flex flex-col">
          <div className="p-4 border-b border-dark-700/50">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-dark-500" />
              <input className="input-field pl-10 py-2.5 text-sm" placeholder="Konuşma ara..." />
            </div>
          </div>
          <div className="flex-1 overflow-y-auto">
            {loading ? (
              <div className="flex items-center justify-center h-32">
                <div className="w-6 h-6 border-2 border-nexora-500/30 border-t-nexora-500 rounded-full animate-spin" />
              </div>
            ) : conversations.length === 0 ? (
              <p className="text-dark-500 text-sm text-center py-8">Henüz konuşma yok</p>
            ) : conversations.map(c => (
              <button key={c.id} onClick={() => loadDetail(c.id)}
                className={`w-full p-4 text-left border-b border-dark-800/50 transition-colors hover:bg-dark-800/50 ${selected === c.id ? 'bg-nexora-500/10 border-l-2 border-l-nexora-500' : ''}`}>
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-emerald-500/15 flex items-center justify-center text-emerald-400 text-sm font-bold flex-shrink-0">
                    {(c.customer_name || '?')[0]}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex justify-between items-center">
                      <p className="text-sm font-medium text-white truncate">{c.customer_name}</p>
                      <span className="text-[10px] text-dark-500">{c.message_count} mesaj</span>
                    </div>
                    <p className="text-xs text-dark-400 truncate mt-0.5">{c.last_message || 'Mesaj yok'}</p>
                  </div>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Chat Detail */}
        <div className="lg:col-span-2 glass-card overflow-hidden flex flex-col">
          {detail ? (
            <>
              <div className="p-4 border-b border-dark-700/50 flex items-center gap-3 bg-dark-900/50">
                <div className="w-10 h-10 rounded-xl bg-emerald-500/15 flex items-center justify-center text-emerald-400 font-bold">
                  {(detail.customer_name || '?')[0]}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-white truncate">{detail.customer_name}</p>
                  <p className="text-xs text-dark-400">{detail.customer_phone}</p>
                </div>
                <button onClick={toggleAI} 
                  className={`flex items-center gap-2 px-3 py-1.5 rounded-xl text-xs font-medium border transition-all ${
                    detail.is_ai_active 
                    ? 'bg-nexora-500/10 border-nexora-500/20 text-nexora-400' 
                    : 'bg-amber-500/10 border-amber-500/20 text-amber-400'
                  }`}>
                  {detail.is_ai_active ? <Zap className="w-3.5 h-3.5" /> : <ShieldAlert className="w-3.5 h-3.5" />}
                  {detail.is_ai_active ? 'AI Asistan Aktif' : 'Manuel Kontrol'}
                </button>
              </div>

              {/* Messages Area */}
              <div className="flex-1 overflow-y-auto p-4 space-y-4">
                {(detail.messages || []).map((msg, i) => (
                  <div key={i} className={`flex ${msg.role === 'customer' ? 'justify-start' : 'justify-end'}`}>
                    <div className={`max-w-[80%] rounded-2xl px-4 py-3 shadow-sm ${
                      msg.role === 'customer' ? 'bg-dark-700 text-dark-100' :
                      msg.role === 'bot' ? 'bg-nexora-600/20 text-nexora-100 border border-nexora-500/20' :
                      'bg-emerald-600/20 text-emerald-100 border border-emerald-500/20'
                    }`}>
                      <div className="flex items-center gap-1.5 mb-1 opacity-60">
                        {msg.role === 'customer' ? <User className="w-3 h-3" /> : <Bot className="w-3 h-3" />}
                        <span className="text-[10px] font-medium uppercase tracking-wider">
                          {msg.role === 'customer' ? 'Müşteri' : msg.role === 'bot' ? 'AI Bot' : (msg.staff_name || 'Personel')}
                        </span>
                      </div>
                      <p className="text-sm leading-relaxed">{msg.content}</p>
                    </div>
                  </div>
                ))}
              </div>

              {/* Suggestions & Input Area */}
              <div className="p-4 border-t border-dark-700/50 bg-dark-900/30">
                {!detail.is_ai_active && suggestions.length > 0 && (
                  <div className="mb-4 space-y-2">
                    <p className="text-[10px] text-dark-500 font-bold uppercase tracking-widest flex items-center gap-1.5 ml-1 mb-2">
                      <Sparkles className="w-3 h-3 text-nexora-400" /> AI Önerileri
                    </p>
                    <div className="flex flex-wrap gap-2">
                      {suggestions.map((s, i) => (
                        <button key={i} onClick={() => handleSend(s)}
                          className="text-left p-2.5 bg-dark-800 border border-dark-700 rounded-xl text-xs text-dark-300 hover:border-nexora-500/50 hover:text-white transition-all max-w-full truncate">
                          {s}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
                
                <div className="flex items-end gap-2">
                  <button onClick={startListening} disabled={detail.is_ai_active || isListening}
                    className={`w-12 h-12 rounded-xl flex items-center justify-center transition-all ${
                      isListening ? 'bg-red-500 text-white animate-pulse' : 'bg-dark-800 text-dark-400 hover:text-white border border-dark-700'
                    }`}>
                    {isListening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
                  </button>
                  <textarea className="flex-1 input-field py-2.5 h-12 min-h-[48px] max-h-32 resize-none" 
                    placeholder={detail.is_ai_active ? "AI şu an devrede... Müdahale etmek için manuel moda geçin." : "Mesajınızı yazın..."}
                    value={replyText} onChange={e => setReplyText(e.target.value)}
                    disabled={detail.is_ai_active || sending} />
                  <button onClick={() => handleSend()} disabled={detail.is_ai_active || sending || !replyText.trim()}
                    className="w-12 h-12 bg-nexora-600 text-white rounded-xl flex items-center justify-center hover:bg-nexora-500 transition-all active:scale-95 disabled:opacity-50 disabled:bg-dark-700">
                    {sending ? <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" /> : <Send className="w-5 h-5" />}
                  </button>
                </div>
              </div>
            </>
          ) : (
            <div className="flex-1 flex items-center justify-center text-dark-500">
              <div className="text-center">
                <div className="w-20 h-20 bg-dark-800/50 rounded-full flex items-center justify-center mx-auto mb-4 border border-dark-700/30">
                  <MessageSquare className="w-10 h-10 opacity-20" />
                </div>
                <h3 className="text-lg font-medium text-dark-400">Gelen Kutusu</h3>
                <p className="text-sm">Mesajlaşmaya başlamak için soldan bir konuşma seçin</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
