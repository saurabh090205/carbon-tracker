
'use client';

import { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

interface DriversData {
    [key: string]: number;
}

export default function DriversChart() {
    const [data, setData] = useState<any[]>([]);

    useEffect(() => {
        fetch('http://localhost:8000/analysis/drivers')
            .then(res => res.json())
            .then((res: DriversData) => {
                // Transform to array
                const chartData = Object.entries(res).map(([name, value]) => ({
                    name: name.replace(/_/g, ' '),
                    value: value,
                    abs: Math.abs(value)
                })).sort((a, b) => b.abs - a.abs);
                setData(chartData);
            })
            .catch(err => console.error(err));
    }, []);

    return (
        <div className="w-full h-[400px] bg-white/5 border border-white/10 p-6 rounded-xl">
            <h3 className="text-xl font-bold text-white mb-4">Key Drivers (Correlation)</h3>
            <ResponsiveContainer width="100%" height="100%">
                <BarChart layout="vertical" data={data} margin={{ top: 5, right: 30, left: 40, bottom: 5 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                    <XAxis type="number" stroke="#9ca3af" />
                    <YAxis type="category" dataKey="name" stroke="#fff" width={150} tick={{ fontSize: 12 }} />
                    <Tooltip
                        contentStyle={{ backgroundColor: '#1f2937', border: 'none', borderRadius: '8px' }}
                        itemStyle={{ color: '#fff' }}
                    />
                    <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                        {data.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={entry.value > 0 ? '#ef4444' : '#10b981'} />
                        ))}
                    </Bar>
                </BarChart>
            </ResponsiveContainer>
        </div>
    );
}
