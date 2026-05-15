import './globals.css';

export const metadata = {
  title: 'NEXORA — Akıllı İşletme Otomasyon',
  description: 'WhatsApp destekli akıllı işletme otomasyon sistemi',
};

export default function RootLayout({ children }) {
  return (
    <html lang="tr" className="dark">
      <body className="min-h-screen bg-dark-950">{children}</body>
    </html>
  );
}
