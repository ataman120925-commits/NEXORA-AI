/**
 * NEXORA — WhatsApp Service
 * Main entry point with Baileys connection and Express API.
 */
require('dotenv').config();
const express = require('express');
const { SessionManager } = require('./sessionManager');
const { MessageHandler } = require('./messageHandler');
const { ApiClient } = require('./apiClient');

const app = express();
app.use(express.json());

const PORT = process.env.PORT || 3001;
const BUSINESS_ID = parseInt(process.env.BUSINESS_ID || '1');

let sessionManager = null;
let messageHandler = null;
const apiClient = new ApiClient(process.env.BACKEND_API_URL || 'http://localhost:8000');

// ─── Express API Endpoints ───

app.get('/', (req, res) => {
    res.json({
        service: 'NEXORA WhatsApp Service',
        status: sessionManager?.isConnected() ? 'connected' : 'disconnected',
        businessId: BUSINESS_ID
    });
});

app.get('/api/status', (req, res) => {
    res.json({
        connected: sessionManager?.isConnected() || false,
        qrReady: sessionManager?.hasQR() || false,
        uptime: process.uptime()
    });
});

app.get('/api/qr', (req, res) => {
    const qr = sessionManager?.getQR();
    if (qr) {
        res.json({ qr, status: 'waiting_scan' });
    } else if (sessionManager?.isConnected()) {
        res.json({ qr: null, status: 'connected' });
    } else {
        res.json({ qr: null, status: 'initializing' });
    }
});

// Send message endpoint (called by backend)
app.post('/api/send', async (req, res) => {
    try {
        const { phone, message } = req.body;
        if (!phone || !message) {
            return res.status(400).json({ error: 'phone and message required' });
        }
        const success = await sessionManager?.sendMessage(phone, message);
        res.json({ success, phone });
    } catch (error) {
        console.error('Send error:', error.message);
        res.status(500).json({ error: error.message });
    }
});

// Send media endpoint
app.post('/api/send-media', async (req, res) => {
    try {
        const { phone, mediaUrl, caption, type } = req.body;
        const success = await sessionManager?.sendMedia(phone, mediaUrl, caption, type);
        res.json({ success, phone });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Restart connection
app.post('/api/restart', async (req, res) => {
    console.log('🔄 Restarting WhatsApp connection...');
    await startWhatsApp();
    res.json({ message: 'Restarting...' });
});

// ─── WhatsApp Connection ───

async function startWhatsApp() {
    try {
        messageHandler = new MessageHandler(apiClient, BUSINESS_ID);
        sessionManager = new SessionManager(messageHandler);
        await sessionManager.start();
        console.log('✅ WhatsApp service started');
    } catch (error) {
        console.error('❌ WhatsApp start error:', error.message);
        console.log('⏳ Retrying in 5 seconds...');
        setTimeout(startWhatsApp, 5000);
    }
}

// ─── Start Server ───

app.listen(PORT, () => {
    console.log(`🚀 NEXORA WhatsApp Service running on port ${PORT}`);
    console.log(`📡 Backend API: ${process.env.BACKEND_API_URL}`);
    startWhatsApp();
});
