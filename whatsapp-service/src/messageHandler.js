/**
 * NEXORA — Message Handler
 * Processes incoming WhatsApp messages and routes to backend.
 */
const { MediaHandler } = require('./mediaHandler');

class MessageHandler {
    constructor(apiClient, businessId) {
        this.apiClient = apiClient;
        this.businessId = businessId;
        this.mediaHandler = new MediaHandler();
    }

    async handle(msg, sock) {
        const sender = msg.key.remoteJid;
        const phone = sender.replace('@s.whatsapp.net', '').replace('@g.us', '');

        // Skip group messages for now
        if (sender.endsWith('@g.us')) return;

        // Extract message content
        const { text, type, mediaUrl } = await this._extractContent(msg, sock);

        if (!text && type === 'text') return;

        console.log(`📩 ${phone}: ${text || `[${type}]`}`);

        try {
            // Send to backend webhook
            const response = await this.apiClient.sendToWebhook({
                phone,
                message: text || '',
                type,
                media_url: mediaUrl || null,
                business_id: this.businessId,
            });

            // Send AI response back via WhatsApp
            if (response?.response) {
                await sock.sendMessage(sender, { text: response.response });
                console.log(`🤖 → ${phone}: ${response.response.substring(0, 50)}...`);
            }
        } catch (error) {
            console.error(`❌ Webhook error for ${phone}:`, error.message);
            // Send fallback message
            await sock.sendMessage(sender, {
                text: 'Mesajınız alındı! En kısa sürede size dönüş yapacağız. 🙏'
            });
        }
    }

    async _extractContent(msg, sock) {
        const message = msg.message;

        // Text message
        if (message.conversation) {
            return { text: message.conversation, type: 'text', mediaUrl: null };
        }
        if (message.extendedTextMessage) {
            return { text: message.extendedTextMessage.text, type: 'text', mediaUrl: null };
        }

        // Audio/voice message
        if (message.audioMessage) {
            try {
                const buffer = await this.mediaHandler.downloadMedia(msg, sock);
                const audioBase64 = buffer.toString('base64');
                return { text: '[Sesli mesaj alındı]', type: 'audio', mediaUrl: audioBase64 };
            } catch (e) {
                return { text: '[Sesli mesaj]', type: 'audio', mediaUrl: null };
            }
        }

        // Image
        if (message.imageMessage) {
            const caption = message.imageMessage.caption || '';
            return { text: caption || '[Görsel]', type: 'image', mediaUrl: null };
        }

        // Document
        if (message.documentMessage) {
            return { text: '[Belge]', type: 'document', mediaUrl: null };
        }

        // Sticker
        if (message.stickerMessage) {
            return { text: '[Çıkartma]', type: 'sticker', mediaUrl: null };
        }

        return { text: null, type: 'unknown', mediaUrl: null };
    }
}

module.exports = { MessageHandler };
