/**
 * NEXORA — Session Manager
 * Manages Baileys WhatsApp connection, QR codes, and message sending.
 */
const { default: makeWASocket, useMultiFileAuthState, DisconnectReason, fetchLatestBaileysVersion } = require('@whiskeysockets/baileys');
const pino = require('pino');
const qrcode = require('qrcode-terminal');
const path = require('path');

class SessionManager {
    constructor(messageHandler) {
        this.sock = null;
        this.qr = null;
        this.connected = false;
        this.messageHandler = messageHandler;
        this.authDir = path.join(__dirname, '..', 'auth_session');
    }

    isConnected() { return this.connected; }
    hasQR() { return !!this.qr; }
    getQR() { return this.qr; }

    async start() {
        const { state, saveCreds } = await useMultiFileAuthState(this.authDir);
        const { version } = await fetchLatestBaileysVersion();

        this.sock = makeWASocket({
            version,
            auth: state,
            printQRInTerminal: false,
            logger: pino({ level: 'silent' }),
            browser: ['NEXORA', 'Chrome', '1.0.0'],
        });

        // Connection updates
        this.sock.ev.on('connection.update', (update) => {
            const { connection, lastDisconnect, qr } = update;

            if (qr) {
                this.qr = qr;
                this.connected = false;
                console.log('\n📱 QR Kod hazır — WhatsApp\'tan tarayın:');
                qrcode.generate(qr, { small: true });
            }

            if (connection === 'open') {
                this.qr = null;
                this.connected = true;
                console.log('✅ WhatsApp bağlantısı başarılı!');
            }

            if (connection === 'close') {
                this.connected = false;
                const statusCode = lastDisconnect?.error?.output?.statusCode;
                const shouldReconnect = statusCode !== DisconnectReason.loggedOut;

                if (shouldReconnect) {
                    console.log('🔄 Yeniden bağlanılıyor...');
                    setTimeout(() => this.start(), 3000);
                } else {
                    console.log('❌ Çıkış yapıldı. QR kod ile tekrar bağlanın.');
                }
            }
        });

        // Save credentials
        this.sock.ev.on('creds.update', saveCreds);

        // Incoming messages
        this.sock.ev.on('messages.upsert', async ({ messages, type }) => {
            if (type !== 'notify') return;

            for (const msg of messages) {
                if (msg.key.fromMe) continue;
                if (!msg.message) continue;

                try {
                    await this.messageHandler.handle(msg, this.sock);
                } catch (error) {
                    console.error('Message handling error:', error.message);
                }
            }
        });
    }

    async sendMessage(phone, text) {
        if (!this.sock || !this.connected) {
            throw new Error('WhatsApp bağlı değil');
        }
        const jid = phone.includes('@') ? phone : `${phone.replace(/\D/g, '')}@s.whatsapp.net`;
        await this.sock.sendMessage(jid, { text });
        return true;
    }

    async sendMedia(phone, mediaUrl, caption, type = 'image') {
        if (!this.sock || !this.connected) {
            throw new Error('WhatsApp bağlı değil');
        }
        const jid = phone.includes('@') ? phone : `${phone.replace(/\D/g, '')}@s.whatsapp.net`;
        const mediaTypes = {
            image: { image: { url: mediaUrl }, caption },
            video: { video: { url: mediaUrl }, caption },
            document: { document: { url: mediaUrl }, caption, mimetype: 'application/pdf' },
        };
        await this.sock.sendMessage(jid, mediaTypes[type] || mediaTypes.image);
        return true;
    }
}

module.exports = { SessionManager };
