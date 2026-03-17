import { useState, useEffect, useRef } from 'react'
import { MapContainer, TileLayer, CircleMarker, Tooltip, useMap } from 'react-leaflet'
import Papa from 'papaparse'
import 'leaflet/dist/leaflet.css'
import './App.css'

// Forces Leaflet to recalculate map container size after mount
function InvalidateOnMount() {
  const map = useMap()
  useEffect(() => {
    map.invalidateSize()
  }, [map])
  return null
}

const FIRMS_KEY = 'b5e1e510899bfadc8801b68bd982378c'
const BBOX = '68,6,97,37'
const API_URL = `https://firms.modaps.eosdis.nasa.gov/api/area/csv/${FIRMS_KEY}/VIIRS_SNPP_NRT/${BBOX}/1`

export default function App() {
  const [fires, setFires] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [stats, setStats] = useState({ total: 0, day: 0, night: 0 })

  const fetchData = async () => {
    try {
      const res = await fetch(API_URL)
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const csv = await res.text()
      Papa.parse(csv, {
        header: true,
        dynamicTyping: true,
        skipEmptyLines: true,
        complete: ({ data }) => {
          const valid = data.filter(f => f.latitude != null && f.longitude != null)
          setFires(valid)
          setStats({
            total: valid.length,
            day: valid.filter(f => f.daynight === 'D').length,
            night: valid.filter(f => f.daynight === 'N').length,
          })
          setLoading(false)
        },
      })
    } catch (e) {
      setError(e.message)
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
    const t = setInterval(fetchData, 5 * 60 * 1000)
    return () => clearInterval(t)
  }, [])

  const getColor = (frp) => {
    if (frp > 200) return '#ff2020'
    if (frp > 50)  return '#ff6600'
    return '#ffaa00'
  }

  const getRadius = (frp) => {
    if (!frp) return 5
    return Math.min(Math.max(frp / 15 + 4, 4), 22)
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', background: '#0a0a0a', color: '#fff', fontFamily: 'Inter, sans-serif' }}>

      {/* ── HEADER ── */}
      <header style={{
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        padding: '0 2rem', height: '56px', flexShrink: 0,
        borderBottom: '1px solid rgba(255,255,255,0.08)',
        background: 'rgba(0,0,0,0.6)', backdropFilter: 'blur(12px)',
        position: 'relative', zIndex: 9999,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span style={{
            width: 10, height: 10, borderRadius: '50%',
            background: '#ef4444', boxShadow: '0 0 8px #ef4444',
            animation: 'blink 1.2s ease-in-out infinite'
          }} />
          <span style={{ fontWeight: 800, fontSize: '1rem', letterSpacing: '0.08em', textTransform: 'uppercase' }}>
            India Fire Guard <span style={{ color: 'rgba(255,255,255,0.35)', fontWeight: 400, fontSize: '0.75rem' }}>LIVE v2.1</span>
          </span>
        </div>

        <div style={{ display: 'flex', gap: '2rem', fontSize: '0.8rem', color: 'rgba(255,255,255,0.5)' }}>
          {loading ? (
            <span style={{ color: '#ef4444' }}>● Fetching satellite data…</span>
          ) : error ? (
            <span style={{ color: '#ef4444' }}>⚠ {error}</span>
          ) : (
            <>
              <span><strong style={{ color: '#fff' }}>{stats.total}</strong> total alerts</span>
              <span><strong style={{ color: '#fbbf24' }}>{stats.day}</strong> day</span>
              <span><strong style={{ color: '#818cf8' }}>{stats.night}</strong> night</span>
            </>
          )}
        </div>
      </header>

      {/* ── MAP AREA ── */}
      <div style={{ flex: 1, position: 'relative', overflow: 'hidden' }}>

        {/* Loading overlay */}
        {loading && (
          <div style={{
            position: 'absolute', inset: 0, zIndex: 9998,
            display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
            background: 'rgba(0,0,0,0.75)', backdropFilter: 'blur(4px)',
          }}>
            <div style={{
              width: 44, height: 44, borderRadius: '50%',
              border: '3px solid rgba(239,68,68,0.2)', borderTopColor: '#ef4444',
              animation: 'spin 0.9s linear infinite', marginBottom: '1rem',
            }} />
            <p style={{ color: '#ef4444', fontSize: '0.7rem', letterSpacing: '0.2em', textTransform: 'uppercase', fontFamily: 'monospace' }}>
              Initializing Satellite Uplink…
            </p>
          </div>
        )}

        {/* The map itself — explicit px height so Leaflet can measure it */}
        <MapContainer
          center={[20.5, 78.96]}
          zoom={5}
          style={{ width: '100%', height: '100%' }}
          zoomControl={true}
          scrollWheelZoom={true}
        >
          <InvalidateOnMount />
          <TileLayer
            url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/">CARTO</a>'
            maxZoom={19}
          />

          {fires.map((fire, i) => (
            <CircleMarker
              key={i}
              center={[fire.latitude, fire.longitude]}
              radius={getRadius(fire.frp)}
              pathOptions={{
                color: getColor(fire.frp),
                fillColor: getColor(fire.frp),
                fillOpacity: 0.7,
                weight: 0.5,
                opacity: 0.9,
              }}
            >
              <Tooltip direction="top" sticky>
                <div style={{ fontFamily: 'monospace', fontSize: '11px', lineHeight: 1.6 }}>
                  <div style={{ color: '#ef4444', fontWeight: 700, marginBottom: 4 }}>🔥 Active Hotspot</div>
                  <div>Lat / Lon: {fire.latitude?.toFixed(4)}, {fire.longitude?.toFixed(4)}</div>
                  <div>Power: {fire.frp ? `${Number(fire.frp).toFixed(1)} MW` : 'N/A'}</div>
                  <div>Brightness: {fire.bright_ti4 ? `${(fire.bright_ti4 - 273.15).toFixed(1)}°C` : 'N/A'}</div>
                  <div>Time: {fire.acq_time ?? '—'}  ({fire.daynight === 'D' ? '☀ Day' : '🌙 Night'})</div>
                </div>
              </Tooltip>
            </CircleMarker>
          ))}
        </MapContainer>

        {/* Legend */}
        <div style={{
          position: 'absolute', bottom: 32, right: 20, zIndex: 9000,
          background: 'rgba(0,0,0,0.65)', backdropFilter: 'blur(8px)',
          border: '1px solid rgba(255,255,255,0.1)', borderRadius: 12,
          padding: '12px 16px', fontSize: '11px', fontFamily: 'monospace',
          color: 'rgba(255,255,255,0.6)',
        }}>
          <div style={{ marginBottom: 6, fontWeight: 700, color: 'rgba(255,255,255,0.4)', textTransform: 'uppercase', letterSpacing: '0.1em' }}>FRP Legend</div>
          {[['#ffaa00', '< 50 MW — Low'], ['#ff6600', '50–200 MW — Moderate'], ['#ff2020', '> 200 MW — High']].map(([c, l]) => (
            <div key={c} style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
              <span style={{ width: 10, height: 10, borderRadius: '50%', background: c, display: 'inline-block' }} />
              {l}
            </div>
          ))}
          <div style={{ marginTop: 8, color: 'rgba(255,255,255,0.3)' }}>Size ∝ Radiative Power</div>
        </div>

        {/* Info card */}
        <div style={{
          position: 'absolute', bottom: 32, left: 20, zIndex: 9000, maxWidth: 280,
          background: 'rgba(0,0,0,0.65)', backdropFilter: 'blur(8px)',
          border: '1px solid rgba(255,255,255,0.1)', borderRadius: 16,
          padding: '16px 20px', fontSize: '12px', lineHeight: 1.6,
          color: 'rgba(255,255,255,0.7)',
        }}>
          <div style={{ fontWeight: 700, color: 'rgba(255,255,255,0.35)', fontSize: '10px', textTransform: 'uppercase', letterSpacing: '0.15em', marginBottom: 8 }}>Satellite Source</div>
          NASA FIRMS · VIIRS S-NPP NRT<br />
          Resolution: <span style={{ color: '#ef4444' }}>375m</span><br />
          Coverage: <span style={{ color: '#ef4444' }}>BBOX 68-97°E, 6-37°N</span><br />
          Refresh: every 5 min
        </div>
      </div>

      <style>{`
        @keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.3} }
        @keyframes spin  { to{transform:rotate(360deg)} }
        .leaflet-container { background: #1a1a1a !important; }
      `}</style>
    </div>
  )
}
