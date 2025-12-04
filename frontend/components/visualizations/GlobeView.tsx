
'use client';

import { useState, useEffect, useMemo, useRef } from 'react';
import dynamic from 'next/dynamic';
import { scaleSequential } from 'd3-scale';
import { interpolateYlOrRd } from 'd3-scale-chromatic';

// Dynamically import Globe to avoid SSR issues
const Globe = dynamic(() => import('react-globe.gl'), { ssr: false });

interface GeoData {
    country: string;
    year: number;
    value: number;
    lat?: number;
    lng?: number;
}

interface GlobeViewProps {
    year: number;
}

export default function GlobeView({ year }: GlobeViewProps) {
    const [data, setData] = useState<GeoData[]>([]);
    const [countries, setCountries] = useState<any>({ features: [] });
    const [hoverD, setHoverD] = useState<any | null>(null);
    const globeEl = useRef<any>(null);

    useEffect(() => {
        // Fetch geojson for country polygons
        fetch('https://raw.githubusercontent.com/vasturiano/react-globe.gl/master/example/datasets/ne_110m_admin_0_countries.geojson')
            .then(res => res.json())
            .then(setCountries);

        // Fetch our emissions data
        fetch('http://localhost:8000/analysis/geo-data')
            .then(res => res.json())
            .then(setData)
            .catch(err => console.error("Failed to fetch geo data", err));
    }, []);

    // Filter data for selected year
    const yearData = useMemo(() => {
        return data.filter(d => d.year === year);
    }, [data, year]);

    // Create a map of country -> value for quick lookup
    const dataMap = useMemo(() => {
        const map = new Map();
        yearData.forEach(d => {
            // Normalize country names if needed (simple match for now)
            map.set(d.country, d.value);
        });
        return map;
    }, [yearData]);

    // Color scale
    const colorScale = scaleSequential(interpolateYlOrRd)
        .domain([0, Math.max(...yearData.map(d => d.value) || [100000])]);

    return (
        <div className="relative w-full h-[600px] bg-black rounded-xl overflow-hidden shadow-2xl">
            <div className="absolute top-4 left-4 z-10 bg-black/50 p-4 rounded-lg backdrop-blur-md border border-white/10">
                <h3 className="text-white font-bold text-xl">Global Emissions 3D</h3>
                <p className="text-gray-300 text-sm">Year: {year}</p>
                {hoverD && (
                    <div className="mt-2">
                        <p className="text-emerald-400 font-bold">{hoverD.properties.ADMIN}</p>
                        <p className="text-white">
                            {dataMap.get(hoverD.properties.ADMIN)
                                ? `${Math.round(dataMap.get(hoverD.properties.ADMIN)).toLocaleString()} kt`
                                : 'No Data'}
                        </p>
                    </div>
                )}
            </div>

            <Globe
                ref={globeEl}
                globeImageUrl="//unpkg.com/three-globe/example/img/earth-night.jpg"
                backgroundImageUrl="//unpkg.com/three-globe/example/img/night-sky.png"
                polygonsData={countries.features}
                polygonAltitude={d => d === hoverD ? 0.12 : 0.06}
                polygonCapColor={d => {
                    const val = dataMap.get((d as any).properties.ADMIN);
                    return val ? colorScale(val) : 'rgba(255, 255, 255, 0.1)';
                }}
                polygonSideColor={() => 'rgba(0, 0, 0, 0.5)'}
                polygonStrokeColor={() => '#111'}
                polygonLabel={({ properties: d }: any) => `
          <div class="bg-black/80 p-2 rounded text-white text-xs">
            <b>${d.ADMIN}</b> <br />
            ${dataMap.get(d.ADMIN) ? Math.round(dataMap.get(d.ADMIN)).toLocaleString() : 'N/A'} kt CO2
          </div>
        `}
                onPolygonHover={setHoverD}
                polygonsTransitionDuration={300}
                atmosphereColor="#3a228a"
                atmosphereAltitude={0.25}
            />
        </div>
    );
}
