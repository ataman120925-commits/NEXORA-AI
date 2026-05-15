'use client';
import { useEffect, useState } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import ApiClient from '@/lib/api';
import {
  LayoutDashboard, MessageSquare, Calendar, ShoppingBag, Users, Briefcase,
  UsersRound, BarChart3, Bell, Settings, LogOut, Menu, X, Zap, Send, Server, Search as SearchIcon, Sun, Moon
} from 'lucide-react';

const navItems = [
  { href: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { href: '/dashboard/conversations', label: 'Konuşmalar', icon: MessageSquare },
  { href: '/dashboard/reservations', label: 'Rezervasyonlar', icon: Calendar },
  { href: '/dashboard/orders', label: 'Siparişler', icon: ShoppingBag },
  { href: '/dashboard/customers', label: 'Müşteriler', icon: Users },
  { href: '/dashboard/services', label: 'Hizmetler', icon: Briefcase },
  { href: '/dashboard/staff', label: 'Personel', icon: UsersRound },
  { href: '/dashboard/analytics', label: 'Analizler', icon: BarChart3 },
  { href: '/dashboard/campaigns', label: 'Kampanyalar', icon: Send },
  { href: '/dashboard/notifications', label: 'Bildirimler', icon: Bell },
  { href: '/dashboard/settings', label: 'Ayarlar', icon: Settings },
];

export default function DashboardLayout({ children }) {
  const router = useRouter();
  const pathname = usePathname();
  const [user, setUser] = useState(null);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [theme, setTheme] = useState('dark');

  const toggleTheme = () => {
    const newTheme = theme === 'dark' ? 'light' : 'dark';
    setTheme(newTheme);
    document.documentElement.classList.toggle('light');
  };

  useEffect(() => {
    const u = ApiClient.getUser();
    const t = ApiClient.getToken();
    if (!u || !t) { router.push('/'); return; }
    setUser(u);

    // Request Notification Permission
    if ("Notification" in window && Notification.permission === "default") {
      Notification.requestPermission();
    }

    // Global Search Shortcut (Cmd+K / Ctrl+K)
    const handleKeyDown = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        document.getElementById('global-search')?.focus();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [router]);

  if (!user) return (
    <div className="min-h-screen bg-dark-950 flex items-center justify-center">
      <div className="w-8 h-8 border-2 border-nexora-500/30 border-t-nexora-500 rounded-full animate-spin" />
    </div>
  );

  return (
    <div className="min-h-screen bg-dark-950 flex">
      {/* Mobile overlay */}
      {sidebarOpen && <div className="fixed inset-0 bg-black/60 z-40 lg:hidden" onClick={() => setSidebarOpen(false)} />}

      {/* Sidebar */}
      <aside className={`fixed lg:static inset-y-0 left-0 z-50 w-72 bg-dark-900/95 backdrop-blur-xl border-r border-dark-800 flex flex-col transition-transform duration-300 ${sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}`}>
        {/* Logo */}
        <div className="p-6 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl nexora-gradient flex items-center justify-center">
              <Zap className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-bold text-white">NEXORA</h1>
              <p className="text-[10px] text-dark-500 uppercase tracking-wider">Otomasyon Paneli</p>
            </div>
          </div>
          <button className="lg:hidden text-dark-400" onClick={() => setSidebarOpen(false)}><X className="w-5 h-5" /></button>
        </div>

        {/* Nav */}
        <nav className="flex-1 px-4 py-2 space-y-1 overflow-y-auto">
          {navItems.map(item => {
            const isActive = pathname === item.href || (item.href !== '/dashboard' && pathname.startsWith(item.href));
            const Icon = item.icon;
            return (
              <a key={item.href} href={item.href}
                className={isActive ? 'sidebar-link-active' : 'sidebar-link'}
                onClick={(e) => { e.preventDefault(); router.push(item.href); setSidebarOpen(false); }}>
                <Icon className="w-5 h-5 flex-shrink-0" />
                <span className="text-sm font-medium">{item.label}</span>
                {item.label === 'Konuşmalar' && (
                  <span className="ml-auto w-5 h-5 rounded-full bg-nexora-500 text-white text-[10px] flex items-center justify-center font-bold">3</span>
                )}
              </a>
            );
          })}
        </nav>

        {/* User */}
        <div className="p-4 border-t border-dark-800">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-9 h-9 rounded-xl bg-nexora-500/20 flex items-center justify-center text-nexora-400 font-bold text-sm">
              {user.full_name?.charAt(0) || 'U'}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-white truncate">{user.full_name}</p>
              <p className="text-xs text-dark-500 truncate">{user.role}</p>
            </div>
          </div>
          <button onClick={() => ApiClient.logout()}
            className="w-full flex items-center gap-2 px-3 py-2 text-sm text-dark-400 hover:text-red-400 rounded-lg hover:bg-red-500/10 transition-colors">
            <LogOut className="w-4 h-4" /> Çıkış Yap
          </button>
        </div>
      </aside>

      {/* Main */}
      <main className="flex-1 min-w-0">
        {/* Top bar */}
        <header className="sticky top-0 z-30 h-16 bg-dark-950/80 backdrop-blur-xl border-b border-dark-800/50 flex items-center px-6 gap-4">
          <button className="lg:hidden text-dark-400 hover:text-white" onClick={() => setSidebarOpen(true)}>
            <Menu className="w-6 h-6" />
          </button>
          
          <div className="hidden md:flex items-center flex-1 max-w-md relative group">
            <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-dark-500 group-focus-within:text-nexora-400 transition-colors" />
            <input id="global-search" type="text" placeholder="Hızlı ara... (Ctrl+K)" 
              className="w-full bg-dark-900/50 border border-dark-800 rounded-xl py-2 pl-10 pr-4 text-sm text-white focus:outline-none focus:border-nexora-500/50 focus:ring-1 focus:ring-nexora-500/20 transition-all" />
            <div className="absolute right-3 top-1/2 -translate-y-1/2 flex gap-1 pointer-events-none">
              <kbd className="px-1.5 py-0.5 rounded bg-dark-800 text-[10px] text-dark-500 font-mono">Ctrl</kbd>
              <kbd className="px-1.5 py-0.5 rounded bg-dark-800 text-[10px] text-dark-500 font-mono">K</kbd>
            </div>
          </div>

          <div className="flex-1 md:hidden" />
          <div className="flex items-center gap-6">
            <div className="hidden md:flex items-center gap-4 text-[10px] uppercase tracking-widest font-bold text-dark-500">
              <span className="flex items-center gap-1.5"><div className="w-1.5 h-1.5 rounded-full bg-emerald-500" /> DB</span>
              <span className="flex items-center gap-1.5"><div className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" /> WA</span>
              <span className="flex items-center gap-1.5"><div className="w-1.5 h-1.5 rounded-full bg-nexora-500" /> AI</span>
            </div>
            <div className="h-4 w-px bg-dark-800" />
            <button onClick={toggleTheme} className="w-9 h-9 rounded-xl bg-dark-800 flex items-center justify-center text-dark-400 hover:text-white border border-dark-700/50 transition-all">
              {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </button>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span className="text-xs text-dark-400 font-medium">Sistem Aktif</span>
            </div>
          </div>
        </header>

        <div className="p-6 lg:p-8 max-w-[1600px] mx-auto">
          {children}
        </div>
      </main>
    </div>
  );
}
