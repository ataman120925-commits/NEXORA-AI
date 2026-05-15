<p align="center">
  <h1 align="center">⚡ NEXORA</h1>
  <p align="center"><strong>WhatsApp destekli akıllı işletme otomasyon sistemi</strong></p>
  <p align="center">
    <img src="https://img.shields.io/badge/python-3.12+-blue?style=for-the-badge&logo=python" />
    <img src="https://img.shields.io/badge/next.js-15-black?style=for-the-badge&logo=next.js" />
    <img src="https://img.shields.io/badge/fastapi-0.115+-green?style=for-the-badge&logo=fastapi" />
    <img src="https://img.shields.io/badge/whatsapp-baileys-25D366?style=for-the-badge&logo=whatsapp" />
    <img src="https://img.shields.io/badge/AI-OpenAI-412991?style=for-the-badge&logo=openai" />
  </p>
</p>

---

## 🎯 Nedir?

**NEXORA**, her türlü işletmenin WhatsApp üzerinden müşterileriyle otomatik iletişim kurmasını, rezervasyon almasını, sipariş oluşturmasını ve AI destekli akıllı yanıtlar vermesini sağlayan **tam kapsamlı otomasyon platformudur**.

> 🏪 Restoran · 💇 Kuaför · 🚗 Oto Yıkama · 🏢 Ajans · ✈️ Tatil · 📋 Danışmanlık

---

## ✨ Özellikler

| Özellik | Açıklama |
|---------|----------|
| 🤖 **AI WhatsApp Asistanı** | Müşteri mesajlarını anlayıp otomatik yanıt verir |
| 📅 **Akıllı Rezervasyon** | "Yarın 15.00 boş mu?" → takvim kontrol → otomatik kayıt |
| 🛒 **Sipariş Sistemi** | WhatsApp üzerinden sipariş alma ve takip |
| 💬 **Canlı Konuşma Paneli** | Tüm mesajları gerçek zamanlı izleyin |
| 📊 **AI Analiz Dashboard** | Gelir, müşteri, performans analizleri |
| 🔔 **Akıllı Bildirimler** | Hatırlatma, kampanya, toplu mesaj |
| 👥 **Personel Yönetimi** | Rol bazlı erişim kontrolü |
| 🎙️ **Sesli Mesaj Desteği** | Whisper ile ses → yazı → intent algılama |
| 📄 **PDF Fatura** | Otomatik fatura oluşturma |
| 🏢 **Çoklu İşletme** | Tek sistemde birden fazla işletme |
| 🐳 **Docker Ready** | Tek komutla kurulum |

---

## 🏗️ Mimari

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   WhatsApp       │────▶│   NEXORA Backend │────▶│    AI Engine     │
│   (Baileys)      │◀────│   (FastAPI)      │◀────│   (OpenAI)      │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                               │    ▲
                               │    │ WebSocket
                               ▼    │
                        ┌──────────────────┐
                        │  Admin Dashboard  │
                        │  (Next.js)        │
                        └──────────────────┘
```

---

## 🚀 Hızlı Başlangıç

### Gereksinimler
- Python 3.12+
- Node.js 20+
- (Opsiyonel) Docker & Docker Compose

### 1. Backend

```bash
cd backend
pip install -r app/requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

### 3. WhatsApp Service

```bash
cd whatsapp-service
npm install
npm start
```

### Docker ile (Tümü)

```bash
docker-compose up -d
```

---

## 📂 Proje Yapısı

```
NEXORA/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── models/       # SQLAlchemy modelleri
│   │   ├── schemas/      # Pydantic şemaları
│   │   ├── routes/       # API endpoint'leri
│   │   ├── services/     # İş mantığı
│   │   ├── middleware/   # Auth middleware
│   │   └── utils/        # Yardımcı araçlar
│   └── Dockerfile
├── frontend/             # Next.js dashboard
│   └── src/app/dashboard/
├── whatsapp-service/     # Baileys WhatsApp botu
│   └── src/
├── ai-engine/            # AI modülleri
│   ├── chat_engine.py
│   ├── intent_detector.py
│   ├── voice_processor.py
│   └── sales_assistant.py
├── docker-compose.yml
└── README.md
```

---

## 🔌 API Endpoints

| Method | Endpoint | Açıklama |
|--------|----------|----------|
| POST | `/api/auth/setup` | İlk kurulum |
| POST | `/api/auth/login` | Giriş |
| GET | `/api/analytics/dashboard` | Dashboard verileri |
| CRUD | `/api/customers/` | Müşteri yönetimi |
| CRUD | `/api/reservations/` | Rezervasyon yönetimi |
| CRUD | `/api/orders/` | Sipariş yönetimi |
| CRUD | `/api/services/` | Hizmet yönetimi |
| CRUD | `/api/staff/` | Personel yönetimi |
| GET | `/api/conversations/` | Konuşma geçmişi |
| POST | `/api/notifications/bulk` | Toplu bildirim |
| WS | `/ws/{business_id}` | Gerçek zamanlı |

📖 **Swagger Docs:** `http://localhost:8000/docs`

---

## 🛡️ Teknolojiler

| Katman | Teknoloji |
|--------|-----------|
| Backend | Python, FastAPI, SQLAlchemy, PostgreSQL/SQLite |
| Frontend | Next.js 15, React 19, Tailwind CSS |
| AI | OpenAI GPT-4o, Whisper |
| WhatsApp | Baileys (unofficial API) |
| Realtime | WebSocket |
| Deploy | Docker, Docker Compose |

---

## 📜 Lisans

MIT License — Özgürce kullanın, geliştirin, paylaşın.

---

<p align="center">
  <strong>⚡ NEXORA</strong> — İşletmenizi geleceğe taşıyın
</p>
