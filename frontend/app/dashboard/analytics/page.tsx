
"use client";
import { useEffect, useState } from 'react';
import api from '@/lib/api';
import {
    LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
    PieChart, Pie, Cell, Legend, BarChart, Bar, AreaChart, Area
} from 'recharts';
import { Loader2, TrendingUp, PieChart as PieIcon, BarChart3, Activity, ArrowUpRight, Calendar, Filter } from 'lucide-react';

const COLORS = ['#10B981', '#3B82F6', '#F59E0B', '#EF4444', '#8B5CF6'];

export default function AnalyticsPage() {
    const [emissions, setEmissions] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchEmissions = async () => {
            try {
                const response = await api.get('/emissions');
                setEmissions(response.data);
            } catch (error) {
                console.error("Failed to fetch emissions", error);
            } finally {
                setLoading(false);
            }
        };
        fetchEmissions();
    }, []);

    if (loading) {
        return (
            <div className="flex items-center justify-center h-[80vh] bg-slate-50">
                <Loader2 className="w-10 h-10 animate-spin text-emerald-600" />
            </div>
        );
    }

    // Process data for charts
    // 1. Trends (Line Chart) - Group by Date
    const trendData = emissions.reduce((acc: any[], curr: any) => {
        const date = new Date(curr.date).toLocaleDateString();
        const existing = acc.find(item => item.date === date);
        if (existing) {
            existing.co2e += curr.co2e;
        } else {
            acc.push({ date, co2e: curr.co2e });
        }
        return acc;
    }, []).sort((a: any, b: any) => new Date(a.date).getTime() - new Date(b.date).getTime());

    // 2. Category Breakdown (Pie Chart)
    const categoryData = emissions.reduce((acc: any[], curr: any) => {
        const category = curr.category || 'Other';
        const existing = acc.find(item => item.name === category);
        if (existing) {
            existing.value += curr.co2e;
        } else {
            acc.push({ name: category, value: curr.co2e });
        }
        return acc;
    }, []);

    const totalEmissions = emissions.reduce((sum: number, curr: any) => sum + curr.co2e, 0);

    return (
        <div className="min-h-screen bg-slate-50 text-slate-900 p-8 space-y-8 font-sans relative overflow-hidden">

            {/* Faint Background Designs */}
            <div className="absolute inset-0 pointer-events-none overflow-hidden">
                <TrendingUp className="absolute top-20 right-10 w-96 h-96 text-emerald-900/5 -rotate-12" />
                <PieIcon className="absolute bottom-20 left-10 w-64 h-64 text-blue-900/5 rotate-12" />
                <Activity className="absolute top-1/3 left-1/4 w-48 h-48 text-purple-900/5" />
            </div>

            <div className="relative z-10 max-w-7xl mx-auto space-y-8">
                <header className="flex justify-between items-end">
                    <div>
                        <h1 className="text-4xl font-bold text-slate-900 mb-2 tracking-tight">Analytics Dashboard</h1>
                        <p className="text-slate-500 text-lg">Deep dive into your carbon footprint data and trends.</p>
                    </div>
                    <div className="flex gap-3">
                        <button className="flex items-center gap-2 px-4 py-2 bg-white border border-slate-200 rounded-xl text-slate-600 hover:bg-slate-50 transition-colors shadow-sm font-medium">
                            <Calendar className="w-4 h-4" /> Last 30 Days
                        </button>
                        <button className="flex items-center gap-2 px-4 py-2 bg-white border border-slate-200 rounded-xl text-slate-600 hover:bg-slate-50 transition-colors shadow-sm font-medium">
                            <Filter className="w-4 h-4" /> Filter
                        </button>
                    </div>
                </header>

                {/* KPI Cards */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
                        <p className="text-sm font-bold text-slate-400 uppercase tracking-wider mb-1">Total Emissions</p>
                        <div className="flex items-baseline gap-2">
                            <h3 className="text-3xl font-bold text-slate-900">{totalEmissions.toFixed(1)}</h3>
                            <span className="text-sm text-slate-500">kg CO2e</span>
                        </div>
                    </div>
                    <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
                        <p className="text-sm font-bold text-slate-400 uppercase tracking-wider mb-1">Records</p>
                        <div className="flex items-baseline gap-2">
                            <h3 className="text-3xl font-bold text-slate-900">{emissions.length}</h3>
                            <span className="text-sm text-slate-500">entries</span>
                        </div>
                    </div>
                    <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
                        <p className="text-sm font-bold text-slate-400 uppercase tracking-wider mb-1">Status</p>
                        <div className="flex items-center gap-2">
                            <div className="w-3 h-3 bg-emerald-500 rounded-full animate-pulse"></div>
                            <h3 className="text-xl font-bold text-slate-900">Tracking Active</h3>
                        </div>
                    </div>
                </div>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                    {/* Trend Chart */}
                    <div className="bg-white p-8 rounded-3xl shadow-sm border border-slate-100 hover:shadow-md transition-shadow">
                        <div className="flex items-center justify-between mb-8">
                            <div className="flex items-center gap-3">
                                <div className="p-3 bg-emerald-50 rounded-xl">
                                    <TrendingUp className="w-6 h-6 text-emerald-600" />
                                </div>
                                <div>
                                    <h3 className="text-xl font-bold text-slate-900">Emission Trends</h3>
                                    <p className="text-sm text-slate-500">Historical CO2e output over time</p>
                                </div>
                            </div>
                            <button className="p-2 hover:bg-slate-50 rounded-lg transition-colors">
                                <ArrowUpRight className="w-5 h-5 text-slate-400" />
                            </button>
                        </div>
                        <div className="h-[350px]">
                            <ResponsiveContainer width="100%" height="100%">
                                <AreaChart data={trendData}>
                                    <defs>
                                        <linearGradient id="colorCo2" x1="0" y1="0" x2="0" y2="1">
                                            <stop offset="5%" stopColor="#10B981" stopOpacity={0.2} />
                                            <stop offset="95%" stopColor="#10B981" stopOpacity={0} />
                                        </linearGradient>
                                    </defs>
                                    <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" vertical={false} />
                                    <XAxis dataKey="date" stroke="#94A3B8" fontSize={12} tickLine={false} axisLine={false} dy={10} />
                                    <YAxis stroke="#94A3B8" fontSize={12} tickLine={false} axisLine={false} tickFormatter={(value) => `${value}kg`} dx={-10} />
                                    <Tooltip
                                        contentStyle={{ backgroundColor: '#fff', borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }}
                                        itemStyle={{ color: '#1E293B', fontWeight: 600 }}
                                        cursor={{ stroke: '#CBD5E1', strokeWidth: 1, strokeDasharray: '4 4' }}
                                    />
                                    <Area type="monotone" dataKey="co2e" stroke="#10B981" strokeWidth={3} fillOpacity={1} fill="url(#colorCo2)" />
                                </AreaChart>
                            </ResponsiveContainer>
                        </div>
                    </div>

                    {/* Category Chart */}
                    <div className="bg-white p-8 rounded-3xl shadow-sm border border-slate-100 hover:shadow-md transition-shadow">
                        <div className="flex items-center justify-between mb-8">
                            <div className="flex items-center gap-3">
                                <div className="p-3 bg-blue-50 rounded-xl">
                                    <PieIcon className="w-6 h-6 text-blue-600" />
                                </div>
                                <div>
                                    <h3 className="text-xl font-bold text-slate-900">Category Breakdown</h3>
                                    <p className="text-sm text-slate-500">Distribution by source</p>
                                </div>
                            </div>
                            <button className="p-2 hover:bg-slate-50 rounded-lg transition-colors">
                                <ArrowUpRight className="w-5 h-5 text-slate-400" />
                            </button>
                        </div>
                        <div className="h-[350px]">
                            <ResponsiveContainer width="100%" height="100%">
                                <PieChart>
                                    <Pie
                                        data={categoryData}
                                        cx="50%"
                                        cy="50%"
                                        innerRadius={80}
                                        outerRadius={120}
                                        paddingAngle={5}
                                        dataKey="value"
                                        stroke="none"
                                    >
                                        {categoryData.map((entry: any, index: number) => (
                                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                        ))}
                                    </Pie>
                                    <Tooltip
                                        contentStyle={{ backgroundColor: '#fff', borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }}
                                        itemStyle={{ color: '#1E293B', fontWeight: 600 }}
                                    />
                                    <Legend verticalAlign="bottom" height={36} iconType="circle" wrapperStyle={{ paddingTop: '20px' }} />
                                </PieChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>

                {/* Detailed Table */}
                <div className="bg-white rounded-3xl shadow-sm border border-slate-100 overflow-hidden">
                    <div className="p-8 border-b border-slate-100 flex items-center gap-3">
                        <div className="p-3 bg-slate-50 rounded-xl">
                            <BarChart3 className="w-6 h-6 text-slate-600" />
                        </div>
                        <div>
                            <h3 className="text-xl font-bold text-slate-900">Recent Records</h3>
                            <p className="text-sm text-slate-500">Detailed log of all entries</p>
                        </div>
                    </div>
                    <div className="overflow-x-auto">
                        <table className="w-full text-left text-sm text-slate-600">
                            <thead className="bg-slate-50 text-xs uppercase font-bold text-slate-400 tracking-wider">
                                <tr>
                                    <th className="px-8 py-5">Date</th>
                                    <th className="px-8 py-5">Category</th>
                                    <th className="px-8 py-5">Description</th>
                                    <th className="px-8 py-5">Value</th>
                                    <th className="px-8 py-5 text-right">CO2e (kg)</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-100">
                                {emissions.length === 0 ? (
                                    <tr>
                                        <td colSpan={5} className="px-8 py-12 text-center text-slate-400">
                                            No data available yet. Upload a bill to get started!
                                        </td>
                                    </tr>
                                ) : (
                                    emissions.map((e: any) => (
                                        <tr key={e.id} className="hover:bg-slate-50/50 transition-colors group">
                                            <td className="px-8 py-5 font-medium text-slate-900">{new Date(e.date).toLocaleDateString()}</td>
                                            <td className="px-8 py-5">
                                                <span className={`px-3 py-1 rounded-full text-xs font-bold capitalize
                                                    ${e.category === 'electricity' ? 'bg-yellow-100 text-yellow-700' : ''}
                                                    ${e.category === 'lpg' ? 'bg-orange-100 text-orange-700' : ''}
                                                    ${e.category === 'transport' ? 'bg-blue-100 text-blue-700' : ''}
                                                    ${e.category === 'food' ? 'bg-green-100 text-green-700' : ''}
                                                    ${!['electricity', 'lpg', 'transport', 'food'].includes(e.category) ? 'bg-slate-100 text-slate-700' : ''}
                                                `}>
                                                    {e.category}
                                                </span>
                                            </td>
                                            <td className="px-8 py-5 text-slate-500">{e.description}</td>
                                            <td className="px-8 py-5 font-medium">{e.value} <span className="text-slate-400 text-xs">{e.unit}</span></td>
                                            <td className="px-8 py-5 font-bold text-slate-900 text-right">{e.co2e.toFixed(2)}</td>
                                        </tr>
                                    ))
                                )}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
    );
}
