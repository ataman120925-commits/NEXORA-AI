/**
 * NEXORA — Media Handler
 * Downloads and processes media from WhatsApp messages.
 */
const { downloadMediaMessage } = require('@whiskeysockets/baileys');
const fs = require('fs');
const path = require('path');

class MediaHandler {
    constructor() {
        this.mediaDir = path.join(__dirname, '..', 'media');
        if (!fs.existsSync(this.mediaDir)) {
            fs.mkdirSync(this.mediaDir, { recursive: true });
        }
    }

    async downloadMedia(msg, sock) {
        try {
            const buffer = await downloadMediaMessage(msg, 'buffer', {});
            return buffer;
        } catch (error) {
            console.error('Media download error:', error.message);
            throw error;
        }
    }

    async saveMedia(buffer, filename) {
        const filepath = path.join(this.mediaDir, filename);
        fs.writeFileSync(filepath, buffer);
        return filepath;
    }

    getMediaPath(filename) {
        return path.join(this.mediaDir, filename);
    }
}

module.exports = { MediaHandler };
