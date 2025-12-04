
"use client";
import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import api from '@/lib/api';
import Link from 'next/link';
import { Leaf, Lock, Mail, ArrowRight, Globe, Wind } from 'lucide-react';

export default function LoginPage() {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [sloganIndex, setSloganIndex] = useState(0);
    const router = useRouter();

    const slogans = [
        "The Earth is what we all have in common.",
        "There is no Planet B.",
        "Act today for a better tomorrow.",
        "Small steps, big impact.",
        "Your carbon footprint matters.",
        "Be part of the solution, not the pollution.",
        "Sustainability is no longer about doing less harm. It's about doing more good."
    ];

    useEffect(() => {
        const interval = setInterval(() => {
            setSloganIndex((prev) => (prev + 1) % slogans.length);
        }, 5000);
        return () => clearInterval(interval);
    }, []);

    const handleLogin = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            const response = await api.post('/auth/login', { email, password });
            localStorage.setItem('token', response.data.access_token);
            localStorage.setItem('role', response.data.role);

            router.push('/dashboard');
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Login failed');
        }
    };

    return (
        <div className="min-h-screen flex flex-col md:flex-row bg-slate-50">
            {/* Left Side - Slogan & Branding */}
            <div className="md:w-1/2 bg-emerald-900 relative overflow-hidden flex flex-col justify-center p-12 text-white">
                <div className="absolute inset-0 opacity-10">
                    <Globe className="absolute top-10 right-10 w-64 h-64 animate-pulse" />
                    <Leaf className="absolute bottom-10 left-10 w-48 h-48 rotate-45" />
                    <Wind className="absolute top-1/2 left-1/2 w-96 h-96 -translate-x-1/2 -translate-y-1/2" />
                </div>

                <div className="relative z-10 max-w-lg">
                    <div className="flex items-center gap-3 mb-8">
                        <div className="bg-white/20 p-3 rounded-xl backdrop-blur-sm">
                            <Leaf className="w-8 h-8 text-emerald-300" />
                        </div>
                        <h1 className="text-3xl font-bold tracking-tight">EcoTrack</h1>
                    </div>

                    <div className="h-32">
                        <p className="text-3xl md:text-4xl font-bold leading-tight transition-all duration-500 ease-in-out">
                            "{slogans[sloganIndex]}"
                        </p>
                    </div>

                    <p className="text-emerald-200/80 mt-8 text-lg">
                        Join thousands of others in tracking and reducing your carbon footprint. Together, we can make a difference.
                    </p>
                </div>
            </div>

            {/* Right Side - Login Form */}
            <div className="md:w-1/2 flex items-center justify-center p-8">
                <div className="w-full max-w-md space-y-8">
                    <div className="text-center md:text-left">
                        <h2 className="text-3xl font-bold text-slate-900">Welcome Back</h2>
                        <p className="text-slate-500 mt-2">Sign in to continue your eco-journey</p>
                    </div>

                    {error && (
                        <div className="bg-red-50 text-red-600 p-4 rounded-xl border border-red-100 text-sm flex items-center gap-2">
                            <div className="w-2 h-2 bg-red-500 rounded-full"></div>
                            {error}
                        </div>
                    )}

                    <form onSubmit={handleLogin} className="space-y-6">
                        <div>
                            <label className="block text-sm font-bold text-slate-700 mb-2">Email Address</label>
                            <div className="relative group">
                                <Mail className="absolute left-4 top-1/2 transform -translate-y-1/2 text-slate-400 group-focus-within:text-emerald-600 transition-colors w-5 h-5" />
                                <input
                                    type="email"
                                    value={email}
                                    onChange={(e) => setEmail(e.target.value)}
                                    className="w-full pl-12 pr-4 py-4 rounded-xl border border-slate-200 focus:ring-2 focus:ring-emerald-500 focus:border-transparent bg-white transition-all outline-none font-medium text-slate-900"
                                    placeholder="you@example.com"
                                    required
                                />
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm font-bold text-slate-700 mb-2">Password</label>
                            <div className="relative group">
                                <Lock className="absolute left-4 top-1/2 transform -translate-y-1/2 text-slate-400 group-focus-within:text-emerald-600 transition-colors w-5 h-5" />
                                <input
                                    type="password"
                                    value={password}
                                    onChange={(e) => setPassword(e.target.value)}
                                    className="w-full pl-12 pr-4 py-4 rounded-xl border border-slate-200 focus:ring-2 focus:ring-emerald-500 focus:border-transparent bg-white transition-all outline-none font-medium text-slate-900"
                                    placeholder="••••••••"
                                    required
                                />
                            </div>
                        </div>

                        <button
                            type="submit"
                            className="w-full bg-emerald-600 hover:bg-emerald-700 text-white font-bold py-4 rounded-xl transition-all transform hover:scale-[1.02] active:scale-[0.98] flex items-center justify-center gap-2 shadow-lg shadow-emerald-600/20"
                        >
                            Sign In <ArrowRight className="w-5 h-5" />
                        </button>
                    </form>

                    <div className="text-center text-sm text-slate-500">
                        Don't have an account?{' '}
                        <Link href="/signup" className="text-emerald-600 hover:text-emerald-700 font-bold hover:underline">
                            Create Account
                        </Link>
                    </div>
                </div>
            </div>
        </div>
    );
}
