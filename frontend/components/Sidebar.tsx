
"use client";
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { LayoutDashboard, Upload, BarChart2, Settings, LogOut, Leaf, Calculator, PieChart } from 'lucide-react';
import { clsx } from 'clsx';

export default function Sidebar() {
    const pathname = usePathname();

    const links = [
        { href: '/dashboard', label: 'Overview', icon: LayoutDashboard },
        { href: '/dashboard/upload', label: 'Upload Bill', icon: Upload },
        { href: '/dashboard/forecasting', label: 'Global Forecasts', icon: BarChart2 },
        { href: '/dashboard/calculator', label: 'Calculator', icon: Calculator },
        { href: '/dashboard/analytics', label: 'Analytics', icon: PieChart },
        { href: '/dashboard/settings', label: 'Settings', icon: Settings },
    ];

    return (
        <div className="w-72 bg-gradient-to-b from-[#0f172a] to-[#064e3b] text-white h-screen flex flex-col fixed left-0 top-0 shadow-2xl z-50">
            {/* Logo Section */}
            <div className="p-8 flex items-center gap-4 border-b border-white/10">
                <div className="bg-emerald-500 p-2.5 rounded-xl shadow-lg shadow-emerald-500/20">
                    <Leaf className="w-6 h-6 text-white" />
                </div>
                <div>
                    <span className="text-xl font-bold tracking-tight block">EcoTrack</span>
                    <span className="text-xs text-emerald-400 font-medium uppercase tracking-wider">Carbon Intelligence</span>
                </div>
            </div>

            {/* Navigation */}
            <nav className="flex-1 p-6 space-y-2 overflow-y-auto">
                <p className="px-4 text-xs font-bold text-slate-400 uppercase tracking-widest mb-4">Menu</p>
                {links.map((link) => {
                    const Icon = link.icon;
                    const isActive = pathname === link.href;
                    return (
                        <Link
                            key={link.href}
                            href={link.href}
                            className={clsx(
                                "flex items-center gap-4 px-4 py-3.5 rounded-xl transition-all duration-300 group relative overflow-hidden",
                                isActive
                                    ? "bg-emerald-600 text-white shadow-lg shadow-emerald-900/20 font-semibold"
                                    : "text-slate-300 hover:bg-white/5 hover:text-white"
                            )}
                        >
                            {isActive && (
                                <div className="absolute left-0 top-0 bottom-0 w-1 bg-emerald-300 rounded-r-full"></div>
                            )}
                            <Icon className={clsx("w-5 h-5 transition-transform group-hover:scale-110", isActive ? "text-emerald-100" : "text-slate-400 group-hover:text-emerald-400")} />
                            {link.label}
                        </Link>
                    );
                })}
            </nav>

            {/* User / Logout Section */}
            <div className="p-6 border-t border-white/10 bg-[#064e3b]/50 backdrop-blur-sm">
                <div className="flex items-center gap-3 mb-4 px-2">
                    <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-emerald-400 to-cyan-400 flex items-center justify-center text-emerald-900 font-bold shadow-lg">
                        ET
                    </div>
                    <div className="flex-1 min-w-0">
                        <p className="text-sm font-bold text-white truncate">EcoTracker User</p>
                        <p className="text-xs text-emerald-300 truncate">Free Plan</p>
                    </div>
                </div>
                <button
                    onClick={() => {
                        localStorage.clear();
                        window.location.href = '/login';
                    }}
                    className="flex items-center justify-center gap-2 px-4 py-3 w-full text-sm font-medium text-red-300 hover:bg-red-500/10 hover:text-red-200 rounded-xl transition-all border border-transparent hover:border-red-500/20"
                >
                    <LogOut className="w-4 h-4" />
                    Sign Out
                </button>
            </div>
        </div>
    );
}
