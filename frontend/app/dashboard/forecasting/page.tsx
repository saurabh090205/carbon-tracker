
'use client';

import { useState, useEffect } from 'react';
import GlobeView from '@/components/visualizations/GlobeView';
import TrendCards from '@/components/visualizations/TrendCards';
import DriversChart from '@/components/visualizations/DriversChart';
import ExplainabilityView from '@/components/visualizations/ExplainabilityView';
import { Play, Pause } from 'lucide-react';

export default function ForecastingPage() {
    const [year, setYear] = useState(2020);
    const [isPlaying, setIsPlaying] = useState(false);

    // Simple animation loop
    useEffect(() => {
        let interval: NodeJS.Timeout;
        if (isPlaying) {
            interval = setInterval(() => {
                setYear(y => (y >= 2023 ? 1990 : y + 1));
            }, 1000);
        }
        return () => clearInterval(interval);
    }, [isPlaying]);

    return (
        <div className="min-h-screen bg-black text-white p-8 space-y-8">
            <header className="flex justify-between items-center">
                <div>
                    <h1 className="text-4xl font-bold bg-gradient-to-r from-emerald-400 to-cyan-400 bg-clip-text text-transparent">
                        Global CO2 Intelligence
                    </h1>
                    <p className="text-gray-400 mt-2">Advanced analytics and forecasting for Agri-Food emissions</p>
                </div>

                <div className="flex items-center gap-4 bg-white/5 p-4 rounded-xl border border-white/10">
                    <button
                        onClick={() => setIsPlaying(!isPlaying)}
                        className="p-3 bg-emerald-500 rounded-full hover:bg-emerald-600 transition-colors"
                    >
                        {isPlaying ? <Pause size={20} /> : <Play size={20} />}
                    </button>

                    <div className="flex flex-col gap-1 w-64">
                        <div className="flex justify-between text-xs text-gray-400">
                            <span>1990</span>
                            <span className="text-emerald-400 font-bold text-lg">{year}</span>
                            <span>2023</span>
                        </div>
                        <input
                            type="range"
                            min="1990"
                            max="2023"
                            value={year}
                            onChange={(e) => setYear(parseInt(e.target.value))}
                            className="w-full accent-emerald-500 h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer"
                        />
                    </div>
                </div>
            </header>

            {/* Top Section: Globe (Centered) */}
            <div className="flex justify-center w-full">
                <div className="w-full max-w-6xl">
                    <GlobeView year={year} />
                </div>
            </div>

            {/* Middle Section: Trends (Full Width) */}
            <div className="space-y-4">
                <h2 className="text-2xl font-bold text-gray-200">Top Emitters & Trends</h2>
                <TrendCards year={year} />
            </div>

            {/* Bottom Section: Analysis (2 Columns) */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                {/* Drivers Chart */}
                <div className="space-y-4">
                    <DriversChart />
                </div>

                {/* Explainability */}
                <div className="space-y-4">
                    <ExplainabilityView />
                </div>
            </div>
        </div>
    );
}
