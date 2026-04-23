import React, { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import './Performance.css';

interface Metric {
  total_tasks: number;
  completed: number;
  failed: number;
  completion_rate: number;
  delta_rate: number;
}

interface Recommendation {
  type: string;
  icon: string;
  message: string;
}

interface Gamification {
  xp: number;
  level: number;
  current_streak: number;
  next_level_xp: number;
}

const Performance: React.FC = () => {
  const [daily, setDaily] = useState<Metric | null>(null);
  const [weekly, setWeekly] = useState<Metric | null>(null);
  const [monthly, setMonthly] = useState<Metric | null>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [recs, setRecs] = useState<Recommendation[]>([]);
  const [gamification, setGamification] = useState<Gamification | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [dRes, wRes, mRes, hRes, rRes, gRes] = await Promise.all([
        api.get('/metrics/daily'),
        api.get('/metrics/weekly'),
        api.get('/metrics/monthly'),
        api.get('/metrics/history?days=7'),
        api.get('/recommendations'),
        api.get('/gamification')
      ]);

      setDaily(dRes.data);
      setWeekly(wRes.data);
      setMonthly(mRes.data);
      
      // Formatear history para recharts
      const histData = Object.keys(hRes.data).map(date => ({
        date,
        rate: hRes.data[date].rate,
        completed: hRes.data[date].completed
      }));
      setHistory(histData);
      
      setRecs(rRes.data.recommendations || []);
      setGamification(gRes.data);
    } catch (error) {
      console.error('Error fetching performance data', error);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) return <div>Cargando dashboard de rendimiento...</div>;

  return (
    <div className="performance-container fade-in">
      <div className="profile-header">
        <h1 className="profile-title">Rendimiento</h1>
      </div>

      {/* Tarjeta de Jugador / Gamificación */}
      {gamification && (
        <div className="glass-panel player-card slide-up">
          <div className="player-level-badge">
            <span className="level-number">{gamification.level}</span>
            <span className="level-label">NIVEL</span>
          </div>
          <div className="player-stats">
            <div className="player-stats-header">
              <h3 style={{ margin: 0 }}>Tu Progreso de Experiencia</h3>
              <span className="xp-text">{gamification.xp} / {gamification.next_level_xp} XP</span>
            </div>
            <div className="xp-bar-bg">
              <div 
                className="xp-bar-fill" 
                style={{ width: `${Math.min((gamification.xp / gamification.next_level_xp) * 100, 100)}%` }}
              ></div>
            </div>
            <p className="player-subtext">Completar tareas de Alta Prioridad te da 50 XP. Media: 30 XP, Baja: 10 XP.</p>
          </div>
        </div>
      )}

      <div className="metrics-grid">
        <div className="glass-panel metric-card slide-up" style={{ animationDelay: '0.1s' }}>
          <span className="metric-title">Tasa de Hoy</span>
          <div className="metric-value">
            {daily?.completion_rate}%
            <span className={`metric-delta ${daily?.delta_rate && daily.delta_rate >= 0 ? 'positive' : 'negative'}`}>
              {daily?.delta_rate && daily.delta_rate > 0 ? '+' : ''}{daily?.delta_rate}%
            </span>
          </div>
          <span className="metric-title" style={{ fontSize: '0.75rem', marginTop: 'auto' }}>
            {daily?.completed} / {daily?.total_tasks} tareas
          </span>
        </div>

        <div className="glass-panel metric-card slide-up" style={{ animationDelay: '0.2s' }}>
          <span className="metric-title">Tasa Semanal</span>
          <div className="metric-value">
            {weekly?.completion_rate}%
            <span className={`metric-delta ${weekly?.delta_rate && weekly.delta_rate >= 0 ? 'positive' : 'negative'}`}>
              {weekly?.delta_rate && weekly.delta_rate > 0 ? '+' : ''}{weekly?.delta_rate}%
            </span>
          </div>
          <span className="metric-title" style={{ fontSize: '0.75rem', marginTop: 'auto' }}>
            {weekly?.completed} / {weekly?.total_tasks} tareas
          </span>
        </div>

        <div className="glass-panel metric-card slide-up" style={{ animationDelay: '0.3s' }}>
          <span className="metric-title">Tasa Mensual</span>
          <div className="metric-value">
            {monthly?.completion_rate}%
            <span className={`metric-delta ${monthly?.delta_rate && monthly.delta_rate >= 0 ? 'positive' : 'negative'}`}>
              {monthly?.delta_rate && monthly.delta_rate > 0 ? '+' : ''}{monthly?.delta_rate}%
            </span>
          </div>
          <span className="metric-title" style={{ fontSize: '0.75rem', marginTop: 'auto' }}>
            {monthly?.completed} / {monthly?.total_tasks} tareas
          </span>
        </div>
      </div>

      {/* Gráfico Histórico */}
      <div className="glass-panel chart-container slide-up" style={{ animationDelay: '0.4s' }}>
        <h3 style={{ marginBottom: '1.5rem', color: 'var(--color-text-main)' }}>Evolución (Últimos 7 días)</h3>
        <ResponsiveContainer width="100%" height="85%">
          <LineChart data={history}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
            <XAxis dataKey="date" stroke="var(--color-text-muted)" />
            <YAxis stroke="var(--color-text-muted)" />
            <Tooltip 
              contentStyle={{ background: 'var(--color-bg-panel)', border: 'none', borderRadius: '8px' }}
              itemStyle={{ color: 'var(--color-primary-emerald)' }}
            />
            <Line type="monotone" dataKey="rate" stroke="var(--color-primary-emerald)" strokeWidth={3} dot={{ r: 6 }} name="% Completado" />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Recomendaciones de IA */}
      <div className="recommendations-section slide-up" style={{ animationDelay: '0.5s' }}>
        <h3 style={{ marginBottom: '0.5rem', color: 'var(--color-text-main)' }}>Insights del Sistema Inteligente</h3>
        {recs.map((rec, i) => (
          <div key={i} className={`glass-panel rec-card type-${rec.type}`}>
            <div className="rec-icon">{rec.icon}</div>
            <div className="rec-text">{rec.message}</div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Performance;
