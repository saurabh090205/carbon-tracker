
'use client';

import { useEffect, useState } from 'react';
import { LineChart, Line, ResponsiveContainer, Tooltip } from 'recharts';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

interface RankingItem {
    rank: number;
    country: string;
    value: number;
    year: number;
}

interface TrendCardsProps {
    year: number;
}

export default function TrendCards({ year }: TrendCardsProps) {
    const [rankings, setRankings] = useState<RankingItem[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetch(`http://localhost:8000/analysis/rankings?year=${year}&top_n=6`)
            .then(res => res.json())
            .then(data => {
                setRankings(data);
                setLoading(false);
            })
            .catch(err => console.error(err));
    }, [year]);

    if (loading) return <div className="text-white">Loading trends...</div>;

    return (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
            {rankings.map((item) => (
                <div key={item.country} className="bg-white/5 border border-white/10 p-4 rounded-xl hover:bg-white/10 transition-all">
                    <div className="flex justify-between items-start mb-2">
                        <div>
                            <span className="text-xs font-mono text-gray-400">#{item.rank}</span>
                            <h4 className="text-lg font-bold text-white leading-tight">{item.country}</h4>
                        </div>
                        <div className="text-right">
                            <div className="text-emerald-400 font-bold">{Math.round(item.value / 1000).toLocaleString()}M</div>
                            <div className="text-xs text-gray-400">kt CO2</div>
                        </div>
                    </div>

                    {/* Sparkline placeholder */}
                    <div className="h-16 w-full mt-2">
                        <ResponsiveContainer width="100%" height="100%">
                            <LineChart data={[
                                { v: item.value * 0.8 },
                                { v: item.value * 0.9 },
                                { v: item.value * 0.85 },
                                { v: item.value * 0.95 },
                                { v: item.value }
                            ]}>
                                <Line type="monotone" dataKey="v" stroke="#10b981" strokeWidth={2} dot={false} />
                            </LineChart>
                        </ResponsiveContainer>
                    </div>
                </div>
            ))}
        </div>
    );
}
