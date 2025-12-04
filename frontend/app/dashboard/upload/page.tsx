
"use client";
import { useState } from 'react';
import api from '@/lib/api';
import { Upload, FileText, Check, AlertCircle, Loader2, Leaf, Wind, Sun, Globe, Cloud } from 'lucide-react';
import { useRouter } from 'next/navigation';

export default function UploadPage() {
    const [file, setFile] = useState<File | null>(null);
    const [loading, setLoading] = useState(false);
    const [parsedData, setParsedData] = useState<any>(null);
    const [error, setError] = useState('');
    const router = useRouter();

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            setFile(e.target.files[0]);
            setError('');
        }
    };

    const handleUpload = async () => {
        if (!file) return;
        setLoading(true);
        setError('');

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await api.post('/ocr/extract', formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
            console.log('OCR Response:', response.data);  // Debug log
            setParsedData(response.data);
        } catch (err: any) {
            setError('Failed to process image. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const handleConfirm = async () => {
        if (!parsedData) return;

        try {
            await api.post('/emissions', {
                category: 'electricity',
                value: parsedData.parsed_data?.units || 0,
                unit: 'kWh',
                sub_type: null,
                description: `Bill Upload - Amount: ${parsedData.parsed_data?.amount}`
            });
            router.push('/dashboard');
        } catch (err) {
            setError('Failed to save emission data.');
        }
    };

    return (
        <div className="w-full min-h-screen bg-gray-50 text-gray-900 p-8">
            <div className="max-w-3xl mx-auto relative flex flex-col justify-center min-h-[80vh]">
                {/* Decorative Background Elements */}
                <div className="absolute top-0 right-0 -z-10 opacity-10">
                    <Globe className="w-64 h-64 text-green-600" />
                </div>
                <div className="absolute bottom-0 left-0 -z-10 opacity-10">
                    <Sun className="w-48 h-48 text-yellow-500" />
                </div>

                <header className="mb-8 text-center">
                    <h1 className="text-4xl font-bold text-gray-900 mb-2">Upload Bill</h1>
                    <p className="text-gray-500 text-lg">Scan your electricity or fuel bills to automatically track emissions.</p>
                </header>

                <div className="bg-white rounded-3xl shadow-xl border border-gray-200 p-10 relative overflow-hidden">
                    {!parsedData ? (
                        <div className="space-y-8">
                            {/* Upload Area */}
                            <div className="border-2 border-dashed border-green-200 rounded-2xl p-16 text-center hover:border-green-500 transition-all cursor-pointer relative bg-green-50/50 group">
                                <input
                                    type="file"
                                    onChange={handleFileChange}
                                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-20"
                                    accept="image/*,application/pdf"
                                />

                                {/* Illustration Composition */}
                                <div className="relative h-48 mb-6 flex items-center justify-center">
                                    {/* Center Upload Icon */}
                                    <div className="relative z-10 bg-green-100 p-6 rounded-full group-hover:scale-110 transition-transform duration-300 shadow-sm">
                                        <Upload className="w-12 h-12 text-green-600" />
                                    </div>

                                    {/* Decorative Icons mimicking the illustration */}
                                    <Leaf className="absolute left-1/4 top-1/2 -translate-y-1/2 w-16 h-16 text-green-500/20 -rotate-12" />
                                    <Wind className="absolute right-1/4 top-1/3 w-12 h-12 text-blue-400/20" />
                                    <Cloud className="absolute left-1/3 bottom-0 w-10 h-10 text-gray-400/20" />
                                    <Sun className="absolute right-1/3 top-0 w-10 h-10 text-yellow-400/20" />
                                </div>

                                <div className="relative z-10">
                                    <p className="text-2xl font-semibold text-gray-900 mb-2">
                                        {file ? file.name : "Click to upload or drag and drop"}
                                    </p>
                                    <p className="text-gray-500">
                                        Supports JPG, PNG, PDF (Max 5MB)
                                    </p>
                                </div>
                            </div>

                            {error && (
                                <div className="flex items-center gap-2 text-red-600 bg-red-50 p-4 rounded-xl border border-red-100">
                                    <AlertCircle className="w-5 h-5" />
                                    <span className="font-medium">{error}</span>
                                </div>
                            )}

                            <button
                                onClick={handleUpload}
                                disabled={!file || loading}
                                className="w-full bg-green-600 hover:bg-green-700 text-white text-lg font-bold py-4 rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-3 shadow-lg shadow-green-600/20 hover:shadow-green-600/40"
                            >
                                {loading ? <Loader2 className="w-6 h-6 animate-spin" /> : <FileText className="w-6 h-6" />}
                                {loading ? 'Processing...' : 'Process Bill'}
                            </button>
                        </div>
                    ) : (
                        <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
                            <div className="flex items-center justify-center gap-3 text-green-600 bg-green-50 p-6 rounded-xl border border-green-100">
                                <div className="bg-green-100 p-2 rounded-full">
                                    <Check className="w-6 h-6" />
                                </div>
                                <span className="text-xl font-bold">Bill processed successfully!</span>
                            </div>

                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                {/* Display all non-null fields dynamically */}
                                {parsedData.parsed_data?.units != null && (
                                    <div className="p-6 bg-gray-50 rounded-2xl border border-gray-200">
                                        <p className="text-sm text-gray-500 mb-2 uppercase tracking-wider font-semibold">Detected Usage</p>
                                        <p className="text-3xl font-bold text-gray-900">{parsedData.parsed_data.units} <span className="text-lg text-gray-500 font-normal">kWh</span></p>
                                    </div>
                                )}

                                {parsedData.parsed_data?.amount != null && (
                                    <div className="p-6 bg-gray-50 rounded-2xl border border-gray-200">
                                        <p className="text-sm text-gray-500 mb-2 uppercase tracking-wider font-semibold">Bill Amount</p>
                                        <p className="text-3xl font-bold text-gray-900">₹{parsedData.parsed_data.amount}</p>
                                    </div>
                                )}

                                {parsedData.parsed_data?.date && (
                                    <div className="p-6 bg-gray-50 rounded-2xl border border-gray-200">
                                        <div className="flex justify-between items-center mb-2">
                                            <p className="text-sm text-gray-500 uppercase tracking-wider font-semibold">Bill Date</p>
                                            {parsedData.parsed_data?.category && (
                                                <span className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-xs font-medium capitalize">
                                                    {parsedData.parsed_data.category}
                                                </span>
                                            )}
                                        </div>
                                        <p className="text-2xl font-bold text-gray-900">{parsedData.parsed_data.date}</p>
                                    </div>
                                )}

                                {parsedData.parsed_data?.due_date && (
                                    <div className="p-6 bg-gray-50 rounded-2xl border border-gray-200">
                                        <p className="text-sm text-gray-500 mb-2 uppercase tracking-wider font-semibold">Due Date</p>
                                        <p className="text-2xl font-bold text-gray-900">{parsedData.parsed_data.due_date}</p>
                                    </div>
                                )}

                                {parsedData.parsed_data?.provider && (
                                    <div className="p-6 bg-gray-50 rounded-2xl border border-gray-200">
                                        <p className="text-sm text-gray-500 mb-2 uppercase tracking-wider font-semibold">Provider</p>
                                        <p className="text-xl font-bold text-gray-900">{parsedData.parsed_data.provider}</p>
                                    </div>
                                )}

                                {parsedData.parsed_data?.consumer_number && (
                                    <div className="p-6 bg-gray-50 rounded-2xl border border-gray-200">
                                        <p className="text-sm text-gray-500 mb-2 uppercase tracking-wider font-semibold">Consumer No</p>
                                        <p className="text-xl font-bold text-gray-900">{parsedData.parsed_data.consumer_number}</p>
                                    </div>
                                )}

                                {parsedData.parsed_data?.meter_number && (
                                    <div className="p-6 bg-gray-50 rounded-2xl border border-gray-200">
                                        <p className="text-sm text-gray-500 mb-2 uppercase tracking-wider font-semibold">Meter Number</p>
                                        <p className="text-xl font-bold text-gray-900">{parsedData.parsed_data.meter_number}</p>
                                    </div>
                                )}

                                {parsedData.parsed_data?.tariff && (
                                    <div className="p-6 bg-gray-50 rounded-2xl border border-gray-200">
                                        <p className="text-sm text-gray-500 mb-2 uppercase tracking-wider font-semibold">Tariff</p>
                                        <p className="text-lg font-bold text-gray-900">{parsedData.parsed_data.tariff}</p>
                                    </div>
                                )}

                                {parsedData.parsed_data?.billing_period && (
                                    <div className="col-span-1 md:col-span-2 p-6 bg-gray-50 rounded-2xl border border-gray-200">
                                        <p className="text-sm text-gray-500 mb-2 uppercase tracking-wider font-semibold">Billing Period</p>
                                        <p className="text-lg font-bold text-gray-900">{parsedData.parsed_data.billing_period}</p>
                                    </div>
                                )}

                                {parsedData.parsed_data?.current_reading != null && (
                                    <div className="p-6 bg-gray-50 rounded-2xl border border-gray-200">
                                        <p className="text-sm text-gray-500 mb-2 uppercase tracking-wider font-semibold">Current Reading</p>
                                        <p className="text-2xl font-bold text-gray-900">{parsedData.parsed_data.current_reading}</p>
                                    </div>
                                )}

                                {parsedData.parsed_data?.previous_reading != null && (
                                    <div className="p-6 bg-gray-50 rounded-2xl border border-gray-200">
                                        <p className="text-sm text-gray-500 mb-2 uppercase tracking-wider font-semibold">Previous Reading</p>
                                        <p className="text-2xl font-bold text-gray-900">{parsedData.parsed_data.previous_reading}</p>
                                    </div>
                                )}

                                {parsedData.parsed_data?.name && (
                                    <div className="col-span-1 md:col-span-2 p-6 bg-gray-50 rounded-2xl border border-gray-200">
                                        <p className="text-sm text-gray-500 mb-2 uppercase tracking-wider font-semibold">Consumer Name</p>
                                        <p className="text-lg font-bold text-gray-900">{parsedData.parsed_data.name}</p>
                                    </div>
                                )}

                                {parsedData.parsed_data?.address && (
                                    <div className="col-span-1 md:col-span-2 p-6 bg-gray-50 rounded-2xl border border-gray-200">
                                        <p className="text-sm text-gray-500 mb-2 uppercase tracking-wider font-semibold">Address</p>
                                        <p className="text-base font-medium text-gray-900">{parsedData.parsed_data.address}</p>
                                    </div>
                                )}

                                {parsedData.parsed_data?.mobile && (
                                    <div className="p-6 bg-gray-50 rounded-2xl border border-gray-200">
                                        <p className="text-sm text-gray-500 mb-2 uppercase tracking-wider font-semibold">Mobile</p>
                                        <p className="text-xl font-bold text-gray-900">{parsedData.parsed_data.mobile}</p>
                                    </div>
                                )}

                                <div className="col-span-1 md:col-span-2">
                                    <details className="group">
                                        <summary className="flex items-center gap-2 cursor-pointer text-gray-500 hover:text-gray-700 transition-colors">
                                            <span className="text-sm font-medium">View Raw Extracted Text</span>
                                            <div className="h-px flex-1 bg-gray-200"></div>
                                        </summary>
                                        <div className="mt-4 p-4 bg-gray-50 rounded-xl border border-gray-200">
                                            <p className="text-xs text-gray-600 whitespace-pre-wrap font-mono max-h-40 overflow-y-auto leading-relaxed">
                                                {parsedData.extracted_text || 'No text extracted'}
                                            </p>
                                        </div>
                                    </details>
                                </div>
                            </div>

                            <div className="flex gap-4 pt-4">
                                <button
                                    onClick={() => { setParsedData(null); setFile(null); }}
                                    className="flex-1 px-6 py-4 border-2 border-gray-200 text-gray-700 font-bold rounded-xl hover:bg-gray-50 transition-all"
                                >
                                    Scan Another
                                </button>
                                <button
                                    onClick={handleConfirm}
                                    className="flex-1 px-6 py-4 bg-green-600 hover:bg-green-700 text-white font-bold rounded-xl transition-all shadow-lg shadow-green-600/20 hover:shadow-green-600/40"
                                >
                                    Confirm & Save
                                </button>
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
