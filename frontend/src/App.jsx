import { useState, useEffect } from 'react'
import { MapContainer, TileLayer, CircleMarker, Tooltip, useMap } from 'react-leaflet'
import Papa from 'papaparse'
import 'leaflet/dist/leaflet.css'
import './App.css'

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
  const [cityData, setCityData] = useState([])
  const [alerts, setAlerts] = useState([])
  const [showRiskModal, setShowRiskModal] = useState(false)
  const [selectedCityName, setSelectedCityName] = useState("")
  const mainCities = ["Delhi", "Mumbai", "Kolkata", "Chennai", "Bengaluru", "Hyderabad"]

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
    try {
      const res = await fetch('http://localhost:5000/api/city-status')
      const data = await res.json()
      setCityData(data)
    } catch (e) {
      console.error("City status fetch failed", e)
    }
  }

  const fetchAlerts = async () => {
    try {
      const res = await fetch('http://localhost:5000/api/aqi-alerts')
      const data = await res.json()
      setAlerts(data)
    } catch (e) {
      console.error("Alerts fetch failed", e)
    }
  }

  useEffect(() => {
    fetchData()
    fetchCityStatus()
    fetchAlerts()
    const t = setInterval(() => {
      fetchData()
      fetchCityStatus()
      fetchAlerts()
    }, 30000)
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
            India Fire Guard <span style={{ color: 'rgba(255,255,255,0.35)', fontWeight: 400, fontSize: '0.75rem' }}>DASHBOARD v3.0</span>
          </span>
        </div>

        <div style={{ display: 'flex', gap: '2rem', fontSize: '0.8rem', color: 'rgba(255,255,255,0.5)' }}>
          {loading ? (
            <span style={{ color: '#ef4444' }}>● Live Sync…</span>
          ) : (
            <>
              <span><strong style={{ color: '#fff' }}>{stats.total}</strong> alerts</span>
              <span><strong style={{ color: '#fbbf24' }}>{stats.day}</strong> day</span>
              <span><strong style={{ color: '#818cf8' }}>{stats.night}</strong> night</span>
            </>
          )}
        </div>
      </header>

      {/* ── TOP ALERTS BANNER ── */}
      {alerts.length > 0 && (
        <div style={{
          background: '#7f1d1d', color: '#fef2f2', padding: '8px 2rem',
          fontSize: '11px', display: 'flex', alignItems: 'center', gap: '15px',
          zIndex: 9998, borderBottom: '1px solid rgba(255,0,0,0.3)'
        }}>
          <span style={{ fontWeight: 'bold', display: 'flex', alignItems: 'center', gap: '5px' }}>
            <span style={{ color: '#ff4444' }}>⚠️</span> CRITICAL AQI SPIKE:
          </span>
          <div style={{ display: 'flex', gap: '10px', overflowX: 'auto', whiteSpace: 'nowrap' }}>
            {alerts.map((a, i) => (
              <span key={i} style={{ border: '1px solid rgba(255,255,255,0.2)', padding: '2px 8px', borderRadius: '4px', background: 'rgba(0,0,0,0.2)' }}>
                {a['City Name']}: <strong style={{ color: '#ff4444' }}>{a['AQI Value']}</strong>
              </span>
            ))}
          </div>
        </div>
      )}

      {/* ── MAIN CONTENT ── */}
      <div style={{ flex: 1, display: 'flex', position: 'relative', overflow: 'hidden' }}>
        
        {/* Statistics Sidebar */}
        <aside style={{
          width: 340, background: '#0a0a0a', borderRight: '1px solid rgba(255,255,255,0.05)',
          padding: '24px', display: 'flex', flexDirection: 'column', gap: '24px', zIndex: 9005,
          overflowY: 'auto'
        }}>
          <h2 style={{ fontSize: '10px', color: 'rgba(255,255,255,0.4)', textTransform: 'uppercase', letterSpacing: '2px', marginBottom: '16px' }}>📊 LIVE AQI PERFORMANCE</h2>
          
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
             <div style={{ background: 'rgba(255,255,255,0.03)', padding: '15px', borderRadius: '12px' }}>
                <div style={{ fontSize: '9px', opacity: 0.5 }}>AVG AQI</div>
                <div style={{ fontSize: '18px', fontWeight: 'bold' }}>
                  {cityData.length ? (cityData.reduce((acc, c) => acc + (c.current_aqi || 0), 0) / cityData.length).toFixed(0) : '--'}
                </div>
             </div>
             <div style={{ background: 'rgba(255,255,255,0.03)', padding: '15px', borderRadius: '12px', borderLeft: '3px solid #ef4444' }}>
                <div style={{ fontSize: '9px', opacity: 0.5 }}>ACTIVE ALERTS</div>
                <div style={{ fontSize: '18px', fontWeight: 'bold' }}>{alerts.length}</div>
             </div>
          </div>

          <div style={{ flex: 1, overflowY: 'auto', paddingRight: '10px' }}>
             <h3 style={{ fontSize: '10px', color: '#fbbf24', marginBottom: '15px', textTransform: 'uppercase', letterSpacing: '1px' }}>🏢 PRIORITY AQI WATCHLIST</h3>
             {[...cityData]
               .sort((a, b) => (b.predicted_hike || 0) - (a.predicted_hike || 0))
               .slice(0, 10)
               .map(c => (
                <div key={c.city} style={{ marginBottom: '20px', padding: '12px', background: 'rgba(255,255,255,0.02)', borderRadius: '10px', border: '1px solid rgba(255,255,255,0.05)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                    <span style={{ fontSize: '12px', fontWeight: 'bold' }}>{c.city}</span>
                    <span style={{ fontSize: '10px', color: c.predicted_hike > 50 ? '#ef4444' : '#fbbf24' }}>
                      {Math.round(c.current_aqi)} → {Math.round(c.future_aqi)}
                      {c.predicted_hike > 0 ? ` (+${Math.round(c.predicted_hike)})` : ''}
                    </span>
                  </div>
                  <div style={{ display: 'flex', gap: '5px' }}>
                    <div style={{ flex: 1 }}>
                       <div style={{ height: '3px', background: 'rgba(255,255,255,0.1)', borderRadius: '2px', overflow: 'hidden' }}>
                          <div style={{ height: '100%', width: `${Math.min(c.current_aqi/4, 100)}%`, background: '#22c55e' }} />
                       </div>
                       <span style={{ fontSize: '8px', opacity: 0.4 }}>CURRENT AQI</span>
                    </div>
                    <div style={{ flex: 1 }}>
                       <div style={{ height: '3px', background: 'rgba(255,255,255,0.1)', borderRadius: '2px', overflow: 'hidden' }}>
                          <div style={{ height: '100%', width: `${Math.min(c.future_aqi/4, 100)}%`, background: c.future_aqi > c.current_aqi ? '#ef4444' : '#fbbf24' }} />
                       </div>
                       <span style={{ fontSize: '8px', opacity: 0.4 }}>PROJECTED AQI</span>
                    </div>
                  </div>
                </div>
             ))}
          </div>

          <div style={{ marginTop: 'auto' }}>
            <button 
            onClick={() => {
              setSelectedCityName("");
              setShowRiskModal(true);
            }}
            style={{
              padding: '14px', background: '#fbbf24', color: '#000', border: 'none',
              borderRadius: '12px', fontWeight: 'bold', fontSize: '13px', cursor: 'pointer',
              marginBottom: '20px'
            }}>
            🔍 SELECT CITY TO ANALYZE
          </button>
          </div>
        </aside>

        {/* Map Container */}
        <main style={{ flex: 1, position: 'relative' }}>
          
          {/* Modal Overlay */}
          {showRiskModal && (
            <div style={{
              position: 'absolute', inset: 0, zIndex: 10000,
              background: 'rgba(0,0,0,0.9)', backdropFilter: 'blur(12px)',
              display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '40px'
            }}>
              <div style={{
                width: '100%', maxWidth: '700px', background: '#0f0f0f', border: '1px solid rgba(255,255,255,0.1)',
                borderRadius: '24px', padding: '40px', boxShadow: '0 24px 64px rgba(0,0,0,0.8)'
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '32px' }}>
                  <h2 style={{ fontSize: '24px', fontWeight: 800 }}>Risk Intelligence Report</h2>
                  <button onClick={() => setShowRiskModal(false)} style={{ background: 'rgba(255,255,255,0.05)', border: 'none', color: '#fff', width: '40px', height: '40px', borderRadius: '50%', cursor: 'pointer', fontSize: '20px' }}>×</button>
                </div>

                {!selectedCityName ? (
                  <div style={{ maxHeight: '400px', overflowY: 'auto', paddingRight: '10px' }}>
                    <p style={{ fontSize: '14px', opacity: 0.6, marginBottom: '20px' }}>Choose a city to generate a real-time risk assessment:</p>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                      {cityData.map(c => (
                        <button 
                          key={c.city}
                          onClick={() => setSelectedCityName(c.city)}
                          style={{
                            padding: '15px', background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.05)',
                            borderRadius: '12px', color: '#fff', textAlign: 'left', cursor: 'pointer', fontSize: '14px'
                          }}
                        >
                          {c.city}
                        </button>
                      ))}
                    </div>
                  </div>
                ) : (
                  <div>
                    {cityData.filter(c => c.city === selectedCityName).map(c => (
                      <div key={c.city}>
                         <div style={{ display: 'flex', alignItems: 'baseline', gap: '15px', marginBottom: '30px' }}>
                            <h1 style={{ margin: 0, fontSize: '42px', fontWeight: 900 }}>{c.city}</h1>
                            <span style={{ fontSize: '14px', opacity: 0.4 }}>REPORT GENERATED : {new Date().toLocaleTimeString()}</span>
                         </div>
                         
                         <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
                            <div style={{ background: 'rgba(255,255,255,0.02)', padding: '30px', borderRadius: '20px', border: '1px solid rgba(255,255,255,0.05)' }}>
                               <span style={{ fontSize: '10px', color: '#fbbf24', textTransform: 'uppercase', letterSpacing: '2px' }}>FOREST SENSITIVITY INDEX</span>
                               <div style={{ fontSize: '64px', fontWeight: 900, margin: '15px 0', color: c.risk > 50 ? '#ef4444' : '#fbbf24' }}>
                                 {c.risk}
                               </div>
                               <div style={{ fontSize: '14px', fontWeight: 'bold', color: c.risk > 50 ? '#ef4444' : '#fbbf24' }}>
                                 {c.risk > 50 ? '● EXTREME PRIORITY' : '● STABLE AREA'}
                               </div>
                            </div>

                            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                               <div style={{ background: 'rgba(255,255,255,0.02)', padding: '15px', borderRadius: '15px', border: '1px solid rgba(255,255,255,0.05)' }}>
                                  <span style={{ fontSize: '10px', opacity: 0.4 }}>CURRENT AQI</span>
                                  <div style={{ fontSize: '18px', fontWeight: 'bold', marginTop: '5px' }}>{Math.round(c.current_aqi)}</div>
                               </div>
                               <div style={{ background: 'rgba(255,255,255,0.02)', padding: '15px', borderRadius: '15px', border: '1px solid rgba(255,255,255,0.05)' }}>
                                  <span style={{ fontSize: '10px', opacity: 0.4 }}>PROJECTED 24H AQI</span>
                                  <div style={{ fontSize: '18px', fontWeight: 'bold', color: c.future_aqi > c.current_aqi ? '#ef4444' : '#fbbf24', marginTop: '5px' }}>{Math.round(c.future_aqi)}</div>
                               </div>
                               <div style={{ background: 'rgba(0,255,0,0.04)', padding: '15px', borderRadius: '15px', border: '1px solid rgba(0,255,0,0.1)' }}>
                                  <span style={{ fontSize: '10px', color: '#32cd32' }}>WEATHER TYPE</span>
                                  <div style={{ fontSize: '18px', fontWeight: 'bold', color: '#32cd32', marginTop: '5px' }}>{c.weather.toUpperCase()}</div>
                               </div>
                            </div>
                         </div>

                         <button 
                          onClick={() => setSelectedCityName("")}
                          style={{
                            marginTop: '32px', width: '100%', padding: '15px', background: 'transparent',
                            border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', color: 'rgba(255,255,255,0.4)',
                            cursor: 'pointer', fontSize: '12px', fontWeight: 'bold'
                          }}
                         >
                           ← BACK TO CITY SELECTION
                         </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}

          <MapContainer
            center={[20.5, 78.96]}
            zoom={5}
            style={{ width: '100%', height: '100%' }}
            zoomControl={true}
          >
            <InvalidateOnMount />
            <TileLayer url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png" />

            {cityData.map((c, i) => (
              <CircleMarker 
                key={`city-${i}`} center={[c.lat, c.lon]} radius={8}
                pathOptions={{ color: '#fff', weight: 1, fillColor: '#0ea5e9', fillOpacity: 0.8 }}
              >
                <Tooltip direction="top">
                  <div style={{ padding: 4 }}>
                    <strong>{c.city}</strong><br/>
                    Risk Score: <span style={{ color: '#fbbf24' }}>{c.risk}</span>
                  </div>
                </Tooltip>
              </CircleMarker>
            ))}

            {fires.map((fire, i) => (
              <CircleMarker 
                key={`fire-${i}`} center={[fire.latitude, fire.longitude]} radius={getRadius(fire.frp)}
                pathOptions={{ color: getColor(fire.frp), fillColor: getColor(fire.frp), fillOpacity: 0.7, weight: 0.5 }}
              >
                <Tooltip direction="top" sticky>
                  <div style={{ fontSize: '11px' }}>FRP: {fire.frp} MW</div>
                </Tooltip>
              </CircleMarker>
            ))}
          </MapContainer>

          {/* Legend */}
          <div style={{
            position: 'absolute', bottom: 32, right: 24, zIndex: 9000,
            background: 'rgba(0,0,0,0.7)', backdropFilter: 'blur(12px)',
            border: '1px solid rgba(255,255,255,0.1)', borderRadius: '16px',
            padding: '16px', fontSize: '11px', color: 'rgba(255,255,255,0.7)'
          }}>
            <div style={{ marginBottom: 12, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '1px' }}>Radiative Power</div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {[['#ffaa00', 'Low'], ['#ff6600', 'Moderate'], ['#ff2020', 'High']].map(([c, l]) => (
                <div key={c} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                  <span style={{ width: 10, height: 10, borderRadius: '50%', background: c }} />
                  {l}
                </div>
              ))}
            </div>
          </div>
        </main>
      </div>

      <style>{`
        @keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.3} }
        .leaflet-container { background: #0a0a0a !important; }
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); borderRadius: 10px; }
      `}</style>
    </div>
  )
}
