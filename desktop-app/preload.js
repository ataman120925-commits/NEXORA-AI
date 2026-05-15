const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  platform: process.platform,
  version: '1.0.0'
});

window.addEventListener('DOMContentLoaded', () => {
  console.log('NEXORA Desktop Bridge initialized');
});
