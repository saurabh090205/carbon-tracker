
import Link from "next/link";
import { ArrowRight, Leaf, Globe, Wind, CloudRain, Thermometer } from "lucide-react";

export default function Home() {
  return (
    <div className="min-h-screen bg-slate-900 text-white flex flex-col relative overflow-hidden">

      {/* Animated Background Elements */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-0 left-0 w-full h-full bg-gradient-to-b from-emerald-900/20 to-slate-900 z-0"></div>
        <Globe className="absolute top-20 right-[-100px] w-[600px] h-[600px] text-emerald-800/10 animate-pulse duration-[10000ms]" />
        <Leaf className="absolute bottom-[-50px] left-[-50px] w-[400px] h-[400px] text-green-800/10 rotate-12" />
        <Wind className="absolute top-1/3 left-10 w-32 h-32 text-cyan-800/10 animate-bounce duration-[5000ms]" />
      </div>

      <nav className="p-8 flex justify-between items-center max-w-7xl mx-auto w-full relative z-10">
        <div className="flex items-center gap-3">
          <div className="bg-emerald-500 p-2.5 rounded-xl shadow-lg shadow-emerald-500/20">
            <Leaf className="w-6 h-6 text-white" />
          </div>
          <span className="text-2xl font-bold tracking-tight">EcoTrack</span>
        </div>
        <div className="flex gap-4">
          <Link href="/login" className="px-6 py-2.5 text-slate-300 hover:text-white font-medium transition-colors">
            Login
          </Link>
          <Link href="/signup" className="px-6 py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl font-bold transition-all shadow-lg shadow-emerald-600/20 hover:shadow-emerald-500/40">
            Join the Movement
          </Link>
        </div>
      </nav>

      <main className="flex-1 flex flex-col items-center justify-center text-center p-6 relative z-10">
        <div className="max-w-4xl space-y-8 animate-in fade-in slide-in-from-bottom-8 duration-1000">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-emerald-900/50 border border-emerald-800 text-emerald-400 font-medium text-sm mb-4 backdrop-blur-sm">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
            </span>
            Global Climate Intelligence Platform
          </div>

          <h1 className="text-5xl md:text-7xl font-black tracking-tight leading-tight">
            The Planet Needs <br />
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-emerald-400 to-cyan-400">
              Action, Not Just Words.
            </span>
          </h1>

          <p className="text-xl text-slate-400 max-w-2xl mx-auto leading-relaxed">
            Take control of your environmental impact. Track your carbon footprint, visualize global trends, and discover actionable ways to save our future.
          </p>

          <div className="flex flex-col sm:flex-row gap-5 justify-center items-center pt-8">
            <Link href="/signup" className="px-10 py-5 bg-emerald-500 hover:bg-emerald-400 text-white text-lg rounded-2xl font-bold transition-all transform hover:scale-105 shadow-xl shadow-emerald-500/25 flex items-center gap-3">
              Start Your Journey <ArrowRight className="w-5 h-5" />
            </Link>
            <Link href="/login" className="px-10 py-5 bg-slate-800 hover:bg-slate-700 text-white text-lg rounded-2xl font-bold border border-slate-700 hover:border-emerald-500/50 transition-all">
              Explore Demo
            </Link>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-6xl mx-auto mt-32 w-full px-4">
          <div className="bg-slate-800/50 backdrop-blur-md p-8 rounded-3xl border border-slate-700/50 hover:border-emerald-500/30 transition-all group text-left">
            <div className="w-14 h-14 bg-emerald-900/30 rounded-2xl flex items-center justify-center mb-6 group-hover:bg-emerald-500/20 transition-colors">
              <Globe className="w-7 h-7 text-emerald-400" />
            </div>
            <h3 className="text-xl font-bold text-white mb-3">Global Impact</h3>
            <p className="text-slate-400 leading-relaxed">Visualize real-time CO2 emissions across the globe with our interactive 3D planetary model.</p>
          </div>

          <div className="bg-slate-800/50 backdrop-blur-md p-8 rounded-3xl border border-slate-700/50 hover:border-cyan-500/30 transition-all group text-left">
            <div className="w-14 h-14 bg-cyan-900/30 rounded-2xl flex items-center justify-center mb-6 group-hover:bg-cyan-500/20 transition-colors">
              <CloudRain className="w-7 h-7 text-cyan-400" />
            </div>
            <h3 className="text-xl font-bold text-white mb-3">Climate Data</h3>
            <p className="text-slate-400 leading-relaxed">Access deep analytics on weather patterns, air quality, and emission drivers affecting your region.</p>
          </div>

          <div className="bg-slate-800/50 backdrop-blur-md p-8 rounded-3xl border border-slate-700/50 hover:border-orange-500/30 transition-all group text-left">
            <div className="w-14 h-14 bg-orange-900/30 rounded-2xl flex items-center justify-center mb-6 group-hover:bg-orange-500/20 transition-colors">
              <Thermometer className="w-7 h-7 text-orange-400" />
            </div>
            <h3 className="text-xl font-bold text-white mb-3">Reduce Footprint</h3>
            <p className="text-slate-400 leading-relaxed">Get AI-powered recommendations to lower your personal emissions and contribute to a cooler planet.</p>
          </div>
        </div>
      </main>
    </div>
  );
}
