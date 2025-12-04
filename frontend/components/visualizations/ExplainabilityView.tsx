
'use client';

import { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

export default function ExplainabilityView() {
    const [data, setData] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetch('http://localhost:8000/analysis/explainability')
            .then(res => res.json())
            .then(res => {
                if (res.summary) {
                    const chartData = Object.entries(res.summary).map(([name, value]) => ({
                        name: name.replace(/_/g, ' '),
                        value: value as number
                    }));
                    setData(chartData);
                }
                setLoading(false);
            })
            .catch(err => {
                console.error(err);
                setLoading(false);
            });
    }, []);

    if (loading) return <div className="text-white">Loading model insights...</div>;

    return (
        <div className="w-full h-[400px] bg-white/5 border border-white/10 p-6 rounded-xl">
            <h3 className="text-xl font-bold text-white mb-4">Model Explainability (SHAP)</h3>
            {data.length === 0 ? (
                <div className="flex items-center justify-center h-full text-gray-400">
                    No explainability data available.
                </div>
            ) : (
                <ResponsiveContainer width="100%" height="100%">
                    <BarChart layout="vertical" data={data} margin={{ top: 5, right: 30, left: 40, bottom: 5 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                        <XAxis type="number" stroke="#9ca3af" />
                        <YAxis type="category" dataKey="name" stroke="#fff" width={150} tick={{ fontSize: 12 }} />
                        <Tooltip
                            contentStyle={{ backgroundColor: '#1f2937', border: 'none', borderRadius: '8px' }}
                            itemStyle={{ color: '#fff' }}
                        />
                        <Bar dataKey="value" fill="#8b5cf6" radius={[0, 4, 4, 0]} />
                    </BarChart>
                </ResponsiveContainer>
            )}
        </div>
    );
}
