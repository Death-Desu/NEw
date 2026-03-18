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
  const [logs, setLogs] = useState("")
  const [running, setRunning] = useState(false)
  const [showControlCenter, setShowControlCenter] = useState(false)
  const [cityData, setCityData] = useState([])
  const [fetchingCity, setFetchingCity] = useState(false)

  const runCommand = async (endpoint, payload=null) => {
    setRunning(true)
    setLogs(`Running ${endpoint}...\n`)
    try {
      const res = await fetch(`http://localhost:5000/run/${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: payload ? JSON.stringify(payload) : undefined
      })
      const data = await res.json()
      setLogs((prev) => prev + "\n" + (data.output || data.error || 'Done.'))
    } catch (err) {
      setLogs(`Error connecting to Python backend: ${err.message}\nMake sure that python server.py is running!`)
    } finally {
      setRunning(false)
    }
  }

  const btnStyle = {
    background: '#222', color: '#fff', border: '1px solid #444', 
    padding: '8px', borderRadius: '6px', cursor: 'pointer',
    fontSize: '12px', fontWeight: '600', transition: 'all 0.2s',
    opacity: running ? 0.5 : 1
  }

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

  const fetchCityStatus = async () => {
    setFetchingCity(true)
    try {
      const res = await fetch('http://localhost:5000/api/city-status')
      const data = await res.json()
      setCityData(data)
    } finally {
      setFetchingCity(false)
    }
  }

  useEffect(() => {
    fetchData()
    fetchCityStatus()
    const t = setInterval(fetchData, 5 * 60 * 1000)
    const t2 = setInterval(fetchCityStatus, 10 * 60 * 1000)
    return () => { clearInterval(t); clearInterval(t2); }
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

        {/* Open Control Center Button */}
        <button 
          onClick={() => setShowControlCenter(!showControlCenter)}
          style={{
            position: 'absolute', top: 20, right: 20, zIndex: 9001,
            background: showControlCenter ? '#fbbf24' : '#222', 
            color: showControlCenter ? '#000' : '#fbbf24',
            border: '1px solid rgba(255,255,255,0.2)', borderRadius: '8px',
            padding: '10px 16px', fontSize: '13px', fontWeight: 'bold',
            cursor: 'pointer', boxShadow: '0 4px 12px rgba(0,0,0,0.5)',
            transition: 'all 0.2s', textTransform: 'uppercase', letterSpacing: '1px',
            display: 'flex', alignItems: 'center', gap: '8px'
          }}
        >
          {showControlCenter ? '✖ Close Panel' : '⚙️ Control Center'}
        </button>

        {/* Risk Dashboard Sidebar */}
        <div style={{
          position: 'absolute', top: 20, left: 20, zIndex: 9000, width: 220,
          background: 'rgba(0,0,0,0.7)', backdropFilter: 'blur(10px)',
          border: '1px solid rgba(255,255,255,0.1)', borderRadius: 16,
          padding: '16px', display: 'flex', flexDirection: 'column', gap: '12px',
          boxShadow: '0 8px 32px rgba(0,0,0,0.5)',
        }}>
          <h4 style={{ margin: 0, fontSize: '12px', color: '#fbbf24', textTransform: 'uppercase', letterSpacing: '1px' }}>Risk Dashboard</h4>
          {cityData.length === 0 && <div style={{ fontSize: '11px', opacity: 0.5 }}>Connecting to backend...</div>}
          {cityData.map(c => (
            <div key={c.city} style={{ background: 'rgba(255,255,255,0.05)', padding: '10px', borderRadius: '8px' }}>
              <div style={{ fontWeight: 'bold', fontSize: '12px', marginBottom: '4px' }}>{c.city}</div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '10px', opacity: 0.8 }}>
                <span>Temp: {c.temp}°</span>
                <span style={{ color: '#fbbf24' }}>Score: {c.risk}</span>
              </div>
            </div>
          ))}
          {fetchingCity && <div style={{ fontSize: '9px', color: '#0ea5e9' }}>Refreshing data...</div>}
        </div>

        {/* Backend Tools Panel */}
        {showControlCenter && (
          <div style={{
            position: 'absolute', top: 70, right: 20, zIndex: 9000, width: 350,
            background: 'rgba(0,0,0,0.85)', backdropFilter: 'blur(10px)',
            border: '1px solid rgba(255,255,255,0.1)', borderRadius: 12,
            padding: '16px', display: 'flex', flexDirection: 'column', gap: '8px',
            boxShadow: '0 8px 32px rgba(0,0,0,0.8)',
            animation: 'fadeInDown 0.2s ease-out'
          }}>
            <h3 style={{ margin: 0, fontSize: '14px', color: '#fbbf24', textTransform: 'uppercase', letterSpacing: '1px' }}>Tools & Scripts</h3>
          
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', marginTop: '8px' }}>
            <button disabled={running} onClick={() => runCommand('fire')} style={btnStyle}>NASA Fire</button>
            <button disabled={running} onClick={() => runCommand('ml')} style={btnStyle}>Run ML</button>
            <button disabled={running} onClick={() => runCommand('aqi')} style={btnStyle}>Gen AQI</button>
            <button disabled={running} onClick={() => {
              const city = prompt("Enter city name:", "Delhi");
              if (city) runCommand('weather', { city });
            }} style={btnStyle}>Weather</button>
          </div>

          <textarea 
            readOnly 
            value={logs} 
            placeholder="Terminal Output..."
            style={{ 
              marginTop: '12px', width: '100%', height: 250, background: '#0a0a0a', 
              color: '#32cd32', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '6px', 
              padding: '10px', fontFamily: 'monospace', fontSize: '11px', 
              resize: 'none', outline: 'none', boxSizing: 'border-box'
            }} 
          />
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

          {/* City Markers (from Backend) */}
          {cityData.map((c, i) => (
            <CircleMarker 
              key={`city-${i}`}
              center={[c.lat, c.lon]}
              radius={7}
              pathOptions={{ color: '#fff', weight: 1, fillColor: '#0ea5e9', fillOpacity: 0.8 }}
            >
              <Tooltip direction="top" permanent={false}>
                <div style={{ padding: 4, minWidth: 100 }}>
                  <div style={{ fontWeight: 'bold', borderBottom: '1px solid #ddd', pb: 2, mb: 2 }}>{c.city}</div>
                  {c.error ? <div style={{ color: 'red' }}>Offline</div> : (
                    <>
                      <div>🌡️ {c.temp}°C</div>
                      <div>💨 {c.wind} m/s</div>
                      <div style={{ color: '#fbbf24', fontWeight: 'bold', mt: 1 }}>Risk: {c.risk}</div>
                      <div style={{ fontSize: '9px', opacity: 0.7 }}>{c.weather}</div>
                    </>
                  )}
                </div>
              </Tooltip>
            </CircleMarker>
          ))}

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
        @keyframes fadeInDown { from{opacity:0; transform:translateY(-10px)} to{opacity:1; transform:translateY(0)} }
        .leaflet-container { background: #1a1a1a !important; }
      `}</style>
    </div>
  )
}
