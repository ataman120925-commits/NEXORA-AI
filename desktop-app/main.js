const { app, BrowserWindow, Menu, Tray } = require('electron');
const path = require('path');

let mainWindow;
let tray = null;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 800,
    title: "NEXORA",
    icon: path.join(__dirname, 'icon.ico'),
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    },
    backgroundColor: '#020617', // Dark background
    show: false
  });

  // Load the local Next.js server
  // In production, you would point this to a local build or a hosted URL
  mainWindow.loadURL('http://localhost:3000');

  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });

  // Custom menu
  const menu = Menu.buildFromTemplate([
    {
      label: 'Dosya',
      submenu: [
        { label: 'Yeniden Yükle', role: 'reload' },
        { label: 'Çıkış', click: () => app.quit() }
      ]
    },
    {
      label: 'Görünüm',
      submenu: [
        { label: 'Tam Ekran', role: 'togglefullscreen' },
        { label: 'Geliştirici Araçları', role: 'toggleDevTools' }
      ]
    },
    {
      label: 'Yardım',
      submenu: [
        { label: 'NEXORA Hakkında', click: () => {
          const { dialog } = require('electron');
          dialog.showMessageBox({
            title: 'NEXORA',
            message: 'NEXORA Akıllı İşletme Otomasyonu',
            detail: 'Versiyon 1.0.0\nWhatsApp Destekli AI Sistemi',
            buttons: ['Tamam']
          });
        }}
      ]
    }
  ]);
  Menu.setApplicationMenu(menu);
}

// Tray icon support
function createTray() {
  const iconPath = path.join(__dirname, 'icon.ico');
  // Check if icon exists, fallback if not
  try {
    tray = new Tray(iconPath);
    const contextMenu = Menu.buildFromTemplate([
      { label: 'NEXORA Göster', click: () => mainWindow.show() },
      { label: 'Çıkış', click: () => app.quit() }
    ]);
    tray.setToolTip('NEXORA Automation');
    tray.setContextMenu(contextMenu);
    tray.on('click', () => {
      mainWindow.isVisible() ? mainWindow.hide() : mainWindow.show();
    });
  } catch (e) {
    console.log('Tray icon not found, skipping tray.');
  }
}

app.whenReady().then(() => {
  createWindow();
  createTray();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    // Keep running in background if tray is active
    // app.quit();
  }
});
