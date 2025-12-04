
"use client";
import { useState } from 'react';
import api from '@/lib/api';
import { Zap, Flame, Car, Utensils, Calculator, Save, Leaf, Wind, Droplets } from 'lucide-react';
import { useRouter } from 'next/navigation';

export default function CalculatorPage() {
    const router = useRouter();
    const [activeTab, setActiveTab] = useState('electricity');
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState<any>(null);

    // State for all inputs
    const [inputs, setInputs] = useState({
        electricity: { kwh: 0, bill_amount: 0, provider: '', meter_number: '', date: '' },
        lpg: { kg: 0, cylinders: 0, provider: '', connection_number: '', date: '' },
        transport: { distance_km: 0, mode: 'car_petrol', vehicle_type: '', passengers: 1, fuel_efficiency: 0, date: '' },
        food: { veg_meals: 0, nonveg_meals: 0, milk_litre: 0, packaged_food_kg: 0, beverages_litre: 0, date: '' }
    });

    const handleInputChange = (category: string, field: string, value: any) => {
        setInputs(prev => ({
            ...prev,
            [category]: {
                ...prev[category as keyof typeof prev],
                [field]: value
            }
        }));
    };

    const calculateEmissions = async () => {
        setLoading(true);
        try {
            const payload = {
                electricity: inputs.electricity,
                lpg: inputs.lpg,
                transport: inputs.transport,
                food: inputs.food
            };

            const response = await api.post('/calculator/calculate', payload);
            setResult(response.data.data);
        } catch (error) {
            console.error("Calculation failed", error);
        } finally {
            setLoading(false);
        }
    };

    const saveToDashboard = async () => {
        if (!result) return;
        try {
            const breakdown = result.breakdown;
            const promises = [];

            if (breakdown.electricity > 0) {
                promises.push(api.post('/emissions', {
                    category: 'electricity',
                    value: inputs.electricity.kwh || inputs.electricity.bill_amount,
                    unit: inputs.electricity.kwh ? 'kWh' : 'INR',
                    description: 'Manual Entry - Electricity',
                    co2e: breakdown.electricity,
                    date: inputs.electricity.date || new Date().toISOString().split('T')[0]
                }));
            }
            if (breakdown.lpg > 0) {
                promises.push(api.post('/emissions', {
                    category: 'lpg',
                    value: inputs.lpg.kg || inputs.lpg.cylinders,
                    unit: inputs.lpg.kg ? 'kg' : 'cylinders',
                    description: 'Manual Entry - LPG',
                    co2e: breakdown.lpg,
                    date: inputs.lpg.date || new Date().toISOString().split('T')[0]
                }));
            }
            if (breakdown.transport > 0) {
                promises.push(api.post('/emissions', {
                    category: 'transport',
                    value: inputs.transport.distance_km,
                    unit: 'km',
                    sub_type: inputs.transport.mode,
                    description: `Manual Entry - ${inputs.transport.mode}`,
                    co2e: breakdown.transport,
                    date: inputs.transport.date || new Date().toISOString().split('T')[0]
                }));
            }
            if (breakdown.food > 0) {
                promises.push(api.post('/emissions', {
                    category: 'food',
                    value: 1, // Composite
                    unit: 'entry',
                    description: 'Manual Entry - Food Consumption',
                    co2e: breakdown.food,
                    date: inputs.food.date || new Date().toISOString().split('T')[0]
                }));
            }

            await Promise.all(promises);
            router.push('/dashboard');
        } catch (error) {
            console.error("Failed to save", error);
        }
    };

    const tabs = [
        { id: 'electricity', label: 'Electricity', icon: Zap, color: 'text-yellow-500', bg: 'bg-yellow-50', border: 'border-yellow-200' },
        { id: 'lpg', label: 'LPG / Gas', icon: Flame, color: 'text-orange-500', bg: 'bg-orange-50', border: 'border-orange-200' },
        { id: 'transport', label: 'Transport', icon: Car, color: 'text-blue-500', bg: 'bg-blue-50', border: 'border-blue-200' },
        { id: 'food', label: 'Food', icon: Utensils, color: 'text-green-500', bg: 'bg-green-50', border: 'border-green-200' },
    ];

    // Background Pattern Component
    const BackgroundPattern = ({ type }: { type: string }) => {
        const icons = [];
        const Icon = type === 'electricity' ? Zap : type === 'lpg' ? Flame : type === 'transport' ? Car : Utensils;
        const color = type === 'electricity' ? 'text-yellow-500/5' : type === 'lpg' ? 'text-orange-500/5' : type === 'transport' ? 'text-blue-500/5' : 'text-green-500/5';

        // Generate a grid of icons
        for (let i = 0; i < 20; i++) {
            const style = {
                top: `${Math.random() * 100}%`,
                left: `${Math.random() * 100}%`,
                transform: `rotate(${Math.random() * 360}deg) scale(${0.5 + Math.random()})`,
            };
            icons.push(
                <div key={i} className={`absolute transition-all duration-1000 ${color}`} style={style}>
                    <Icon size={48 + Math.random() * 48} />
                </div>
            );
        }
        return <div className="absolute inset-0 overflow-hidden pointer-events-none">{icons}</div>;
    };

    return (
        <div className="min-h-screen bg-slate-50 p-8 font-sans">
            <div className="max-w-4xl mx-auto space-y-8 animate-in fade-in duration-500">
                <header className="text-center mb-10">
                    <h1 className="text-4xl font-bold text-slate-900 mb-2">Carbon Calculator</h1>
                    <p className="text-slate-500 text-lg">Manually enter your usage to estimate emissions.</p>
                </header>

                <div className="bg-white rounded-3xl shadow-xl border border-slate-100 overflow-hidden relative min-h-[600px] transition-all duration-500">

                    {/* Dynamic Background */}
                    <BackgroundPattern type={activeTab} />

                    {/* Tabs */}
                    <div className="flex border-b border-slate-100 overflow-x-auto relative z-10 bg-white/80 backdrop-blur-sm">
                        {tabs.map((tab) => (
                            <button
                                key={tab.id}
                                onClick={() => setActiveTab(tab.id)}
                                className={`flex-1 flex items-center justify-center gap-2 py-5 px-6 font-bold text-sm uppercase tracking-wider transition-all whitespace-nowrap
                                    ${activeTab === tab.id
                                        ? `${tab.bg} ${tab.color} border-b-4 ${tab.border.replace('border', 'border-b')}`
                                        : 'text-slate-400 hover:text-slate-600 hover:bg-slate-50'}`}
                            >
                                <tab.icon className={`w-5 h-5 ${activeTab === tab.id ? 'scale-110' : ''} transition-transform`} />
                                {tab.label}
                            </button>
                        ))}
                    </div>

                    <div className="p-10 relative z-10">
                        {/* Electricity Form */}
                        {activeTab === 'electricity' && (
                            <div className="space-y-8 animate-in slide-in-from-right-4 duration-500">
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Usage (kWh)</label>
                                        <input
                                            type="number"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-yellow-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.electricity.kwh}
                                            onChange={(e) => handleInputChange('electricity', 'kwh', parseFloat(e.target.value) || 0)}
                                            placeholder="0"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Bill Amount (₹)</label>
                                        <input
                                            type="number"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-yellow-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.electricity.bill_amount}
                                            onChange={(e) => handleInputChange('electricity', 'bill_amount', parseFloat(e.target.value) || 0)}
                                            placeholder="0"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Provider</label>
                                        <input
                                            type="text"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-yellow-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.electricity.provider}
                                            onChange={(e) => handleInputChange('electricity', 'provider', e.target.value)}
                                            placeholder="e.g. Tata Power"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Meter Number</label>
                                        <input
                                            type="text"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-yellow-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.electricity.meter_number}
                                            onChange={(e) => handleInputChange('electricity', 'meter_number', e.target.value)}
                                            placeholder="Optional"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Bill Date</label>
                                        <input
                                            type="date"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-yellow-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.electricity.date}
                                            onChange={(e) => handleInputChange('electricity', 'date', e.target.value)}
                                        />
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* LPG Form */}
                        {activeTab === 'lpg' && (
                            <div className="space-y-8 animate-in slide-in-from-right-4 duration-500">
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Cylinders (14.2kg)</label>
                                        <input
                                            type="number"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-orange-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.lpg.cylinders}
                                            onChange={(e) => handleInputChange('lpg', 'cylinders', parseFloat(e.target.value) || 0)}
                                            placeholder="0"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Weight (kg) - Optional</label>
                                        <input
                                            type="number"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-orange-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.lpg.kg}
                                            onChange={(e) => handleInputChange('lpg', 'kg', parseFloat(e.target.value) || 0)}
                                            placeholder="0"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Provider</label>
                                        <input
                                            type="text"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-orange-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.lpg.provider}
                                            onChange={(e) => handleInputChange('lpg', 'provider', e.target.value)}
                                            placeholder="e.g. Indane"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Date</label>
                                        <input
                                            type="date"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-orange-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.lpg.date}
                                            onChange={(e) => handleInputChange('lpg', 'date', e.target.value)}
                                        />
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Transport Form */}
                        {activeTab === 'transport' && (
                            <div className="space-y-8 animate-in slide-in-from-right-4 duration-500">
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Distance (km)</label>
                                        <input
                                            type="number"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-blue-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.transport.distance_km}
                                            onChange={(e) => handleInputChange('transport', 'distance_km', parseFloat(e.target.value) || 0)}
                                            placeholder="0"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Mode</label>
                                        <select
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-blue-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.transport.mode}
                                            onChange={(e) => handleInputChange('transport', 'mode', e.target.value)}
                                        >
                                            <option value="car_petrol">Car (Petrol)</option>
                                            <option value="car_diesel">Car (Diesel)</option>
                                            <option value="bike">Bike / Scooter</option>
                                            <option value="bus">Bus</option>
                                            <option value="metro">Metro</option>
                                            <option value="train">Train</option>
                                            <option value="flight">Flight</option>
                                        </select>
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Passengers</label>
                                        <input
                                            type="number"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-blue-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.transport.passengers}
                                            min="1"
                                            onChange={(e) => handleInputChange('transport', 'passengers', parseInt(e.target.value) || 1)}
                                            placeholder="1"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Fuel Efficiency (km/L) - Optional</label>
                                        <input
                                            type="number"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-blue-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.transport.fuel_efficiency}
                                            onChange={(e) => handleInputChange('transport', 'fuel_efficiency', parseFloat(e.target.value) || 0)}
                                            placeholder="0"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Date</label>
                                        <input
                                            type="date"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-blue-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.transport.date}
                                            onChange={(e) => handleInputChange('transport', 'date', e.target.value)}
                                        />
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Food Form */}
                        {activeTab === 'food' && (
                            <div className="space-y-8 animate-in slide-in-from-right-4 duration-500">
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Veg Meals</label>
                                        <input
                                            type="number"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-green-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.food.veg_meals}
                                            onChange={(e) => handleInputChange('food', 'veg_meals', parseInt(e.target.value) || 0)}
                                            placeholder="0"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Non-Veg Meals</label>
                                        <input
                                            type="number"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-green-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.food.nonveg_meals}
                                            onChange={(e) => handleInputChange('food', 'nonveg_meals', parseInt(e.target.value) || 0)}
                                            placeholder="0"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Milk (Litres)</label>
                                        <input
                                            type="number"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-green-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.food.milk_litre}
                                            onChange={(e) => handleInputChange('food', 'milk_litre', parseFloat(e.target.value) || 0)}
                                            placeholder="0"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Packaged Food (kg)</label>
                                        <input
                                            type="number"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-green-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.food.packaged_food_kg}
                                            onChange={(e) => handleInputChange('food', 'packaged_food_kg', parseFloat(e.target.value) || 0)}
                                            placeholder="0"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide">Date</label>
                                        <input
                                            type="date"
                                            className="w-full p-4 rounded-xl border border-slate-200 bg-white/50 focus:bg-white focus:ring-2 focus:ring-green-400 focus:border-transparent transition-all outline-none font-medium text-slate-900"
                                            value={inputs.food.date}
                                            onChange={(e) => handleInputChange('food', 'date', e.target.value)}
                                        />
                                    </div>
                                </div>
                            </div>
                        )}

                        <div className="mt-12 flex justify-end">
                            <button
                                onClick={calculateEmissions}
                                disabled={loading}
                                className={`
                                    ${activeTab === 'electricity' ? 'bg-yellow-500 hover:bg-yellow-600 shadow-yellow-500/30' : ''}
                                    ${activeTab === 'lpg' ? 'bg-orange-500 hover:bg-orange-600 shadow-orange-500/30' : ''}
                                    ${activeTab === 'transport' ? 'bg-blue-500 hover:bg-blue-600 shadow-blue-500/30' : ''}
                                    ${activeTab === 'food' ? 'bg-green-500 hover:bg-green-600 shadow-green-500/30' : ''}
                                    text-white font-bold py-4 px-10 rounded-xl transition-all shadow-lg flex items-center gap-3 text-lg
                                `}
                            >
                                <Calculator className="w-6 h-6" />
                                {loading ? 'Calculating...' : 'Calculate Footprint'}
                            </button>
                        </div>
                    </div>
                </div>

                {/* Results Section */}
                {result && (
                    <div className="bg-white rounded-3xl shadow-xl border border-slate-100 p-10 animate-in slide-in-from-bottom-4">
                        <div className="text-center mb-10">
                            <p className="text-slate-500 uppercase tracking-wider font-bold text-sm">Total Estimated Emissions</p>
                            <h2 className="text-6xl font-black text-slate-900 mt-4">
                                {result.total_co2e.toFixed(2)} <span className="text-3xl text-slate-400 font-normal">kg CO2e</span>
                            </h2>
                        </div>

                        <div className="grid grid-cols-2 md:grid-cols-4 gap-6 mb-10">
                            {Object.entries(result.breakdown).map(([key, value]: [string, any]) => (
                                value > 0 && (
                                    <div key={key} className="p-6 bg-slate-50 rounded-2xl text-center border border-slate-100">
                                        <p className="text-xs text-slate-500 uppercase font-bold mb-2">{key}</p>
                                        <p className="text-2xl font-bold text-slate-900">{value.toFixed(1)} kg</p>
                                    </div>
                                )
                            ))}
                        </div>

                        <div className="flex justify-center">
                            <button
                                onClick={saveToDashboard}
                                className="bg-slate-900 hover:bg-slate-800 text-white font-bold py-4 px-10 rounded-xl transition-all flex items-center gap-3 shadow-lg shadow-slate-900/20"
                            >
                                <Save className="w-5 h-5" />
                                Save to Dashboard
                            </button>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
