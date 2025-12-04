
'use client';

import Link from 'next/link';
import { LayoutDashboard, Upload, BarChart2, Calculator, ArrowRight, Leaf, Wind, Zap, TrendingDown, Activity, CloudRain, Globe, Thermometer } from 'lucide-react';

export default function OverviewPage() {
    return (
        <div className="min-h-screen bg-slate-50 text-slate-900 p-8 space-y-8 font-sans relative overflow-hidden">

            {/* Faint Background Designs */}
            <div className="absolute inset-0 pointer-events-none overflow-hidden">
                <Leaf className="absolute top-20 left-10 w-64 h-64 text-emerald-900/5 -rotate-12" />
                <Globe className="absolute top-40 right-20 w-96 h-96 text-blue-900/5 rotate-12" />
                <CloudRain className="absolute bottom-20 left-1/4 w-48 h-48 text-gray-900/5" />
                <Thermometer className="absolute bottom-40 right-10 w-56 h-56 text-orange-900/5 -rotate-6" />
                <Wind className="absolute top-1/2 left-1/2 w-80 h-80 text-teal-900/5 -translate-x-1/2 -translate-y-1/2" />
            </div>

            <div className="relative z-10 max-w-7xl mx-auto">
                {/* Header Section */}
                <div className="mb-10">
                    <h1 className="text-4xl font-bold text-slate-900 mb-2 tracking-tight">
                        EcoTrack Overview
                    </h1>
                    <p className="text-emerald-600 font-medium text-lg max-w-2xl italic">
                        "The Earth is what we all have in common."
                    </p>
                </div>

                {/* Quick Stats Row */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
                    {/* Total Emissions Card */}
                    <div className="bg-white/80 backdrop-blur-sm p-6 rounded-2xl shadow-sm border border-emerald-100 hover:shadow-md transition-all group">
                        <div className="flex justify-between items-start mb-4">
                            <div className="p-3 bg-emerald-50 rounded-xl group-hover:bg-emerald-100 transition-colors">
                                <Leaf className="w-6 h-6 text-emerald-600" />
                            </div>
                            <span className="flex items-center gap-1 text-xs font-bold text-emerald-700 bg-emerald-50 px-2 py-1 rounded-full border border-emerald-100">
                                <TrendingDown className="w-3 h-3" /> 12%
                            </span>
                        </div>
                        <div>
                            <p className="text-sm font-medium text-slate-500 mb-1">Total Emissions</p>
                            <h3 className="text-3xl font-bold text-slate-800">1,240 <span className="text-lg text-slate-400 font-normal">kg</span></h3>
                            <p className="text-xs text-slate-400 mt-2">vs. 1,410 kg last month</p>
                        </div>
                    </div>

                    {/* Air Quality Card */}
                    <div className="bg-white/80 backdrop-blur-sm p-6 rounded-2xl shadow-sm border border-blue-100 hover:shadow-md transition-all group">
                        <div className="flex justify-between items-start mb-4">
                            <div className="p-3 bg-blue-50 rounded-xl group-hover:bg-blue-100 transition-colors">
                                <Wind className="w-6 h-6 text-blue-600" />
                            </div>
                            <span className="flex items-center gap-1 text-xs font-bold text-blue-700 bg-blue-50 px-2 py-1 rounded-full border border-blue-100">
                                <Activity className="w-3 h-3" /> Good
                            </span>
                        </div>
                        <div>
                            <p className="text-sm font-medium text-slate-500 mb-1">Air Quality Index</p>
                            <h3 className="text-3xl font-bold text-slate-800">42 <span className="text-lg text-slate-400 font-normal">AQI</span></h3>
                            <p className="text-xs text-slate-400 mt-2">Station: Downtown Park</p>
                        </div>
                    </div>

                    {/* Energy Saved Card */}
                    <div className="bg-white/80 backdrop-blur-sm p-6 rounded-2xl shadow-sm border border-amber-100 hover:shadow-md transition-all group">
                        <div className="flex justify-between items-start mb-4">
                            <div className="p-3 bg-amber-50 rounded-xl group-hover:bg-amber-100 transition-colors">
                                <Zap className="w-6 h-6 text-amber-600" />
                            </div>
                            <span className="flex items-center gap-1 text-xs font-bold text-amber-700 bg-amber-50 px-2 py-1 rounded-full border border-amber-100">
                                +5% Efficiency
                            </span>
                        </div>
                        <div>
                            <p className="text-sm font-medium text-slate-500 mb-1">Energy Saved</p>
                            <h3 className="text-3xl font-bold text-slate-800">320 <span className="text-lg text-slate-400 font-normal">kWh</span></h3>
                            <p className="text-xs text-slate-400 mt-2">Equivalent to 12 trees planted</p>
                        </div>
                    </div>
                </div>

                {/* Main Navigation / Quick Actions */}
                <div>
                    <h2 className="text-xl font-bold text-slate-800 mb-6 flex items-center gap-2">
                        <LayoutDashboard className="w-5 h-5 text-slate-400" />
                        Dashboard Actions
                    </h2>

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                        {/* Upload Bill Action */}
                        <Link href="/dashboard/upload" className="group relative overflow-hidden bg-white/60 backdrop-blur-md rounded-3xl p-8 border border-white shadow-sm hover:shadow-xl hover:bg-white transition-all duration-300">
                            <div className="relative z-10 flex flex-col h-full">
                                <div className="w-14 h-14 bg-emerald-100 rounded-2xl flex items-center justify-center mb-6 group-hover:bg-emerald-600 transition-colors duration-300 shadow-sm">
                                    <Upload className="w-7 h-7 text-emerald-600 group-hover:text-white transition-colors" />
                                </div>

                                <h3 className="text-xl font-bold text-slate-800 mb-2 group-hover:text-emerald-700 transition-colors">Upload Bill</h3>
                                <p className="text-slate-500 text-sm mb-8 leading-relaxed">
                                    Scan your electricity or fuel bills using our AI OCR to automatically extract and track your carbon data.
                                </p>

                                <div className="mt-auto flex items-center text-emerald-600 font-bold text-sm group-hover:gap-2 transition-all">
                                    Start Upload <ArrowRight className="w-4 h-4 ml-2" />
                                </div>
                            </div>
                        </Link>

                        {/* Calculator Action */}
                        <Link href="/dashboard/calculator" className="group relative overflow-hidden bg-white/60 backdrop-blur-md rounded-3xl p-8 border border-white shadow-sm hover:shadow-xl hover:bg-white transition-all duration-300">
                            <div className="relative z-10 flex flex-col h-full">
                                <div className="w-14 h-14 bg-orange-100 rounded-2xl flex items-center justify-center mb-6 group-hover:bg-orange-600 transition-colors duration-300 shadow-sm">
                                    <Calculator className="w-7 h-7 text-orange-600 group-hover:text-white transition-colors" />
                                </div>

                                <h3 className="text-xl font-bold text-slate-800 mb-2 group-hover:text-orange-700 transition-colors">Carbon Calculator</h3>
                                <p className="text-slate-500 text-sm mb-8 leading-relaxed">
                                    Manually enter your daily usage for transport, food, and energy to get instant emission estimates.
                                </p>

                                <div className="mt-auto flex items-center text-orange-600 font-bold text-sm group-hover:gap-2 transition-all">
                                    Calculate Now <ArrowRight className="w-4 h-4 ml-2" />
                                </div>
                            </div>
                        </Link>

                        {/* Global Forecasts Action */}
                        <Link href="/dashboard/forecasting" className="group relative overflow-hidden bg-white/60 backdrop-blur-md rounded-3xl p-8 border border-white shadow-sm hover:shadow-xl hover:bg-white transition-all duration-300">
                            <div className="relative z-10 flex flex-col h-full">
                                <div className="w-14 h-14 bg-blue-100 rounded-2xl flex items-center justify-center mb-6 group-hover:bg-blue-600 transition-colors duration-300 shadow-sm">
                                    <BarChart2 className="w-7 h-7 text-blue-600 group-hover:text-white transition-colors" />
                                </div>

                                <h3 className="text-xl font-bold text-slate-800 mb-2 group-hover:text-blue-700 transition-colors">Global Intelligence</h3>
                                <p className="text-slate-500 text-sm mb-8 leading-relaxed">
                                    Explore interactive 3D globes, country rankings, and AI-powered emission forecasts.
                                </p>

                                <div className="mt-auto flex items-center text-blue-600 font-bold text-sm group-hover:gap-2 transition-all">
                                    View Forecasts <ArrowRight className="w-4 h-4 ml-2" />
                                </div>
                            </div>
                        </Link>
                    </div>
                </div>
            </div>
        </div>
    );
}
