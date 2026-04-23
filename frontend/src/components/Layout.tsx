import React, { useState, useEffect } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import api from '../api/axiosConfig';
import { useAuth } from '../context/AuthContext';
import { User, Briefcase, CheckSquare, Calendar, BarChart2, LogOut, Flame } from 'lucide-react';
import './Layout.css';

const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { logout } = useAuth();
  const navigate = useNavigate();
  const [dailyProgress, setDailyProgress] = useState(0);
  const [streak, setStreak] = useState(0);

  const fetchProgress = async () => {
    try {
      const res = await api.get('/metrics/daily');
      if (res.data && res.data.completion_rate !== undefined) {
        setDailyProgress(res.data.completion_rate);
      }
      
      const gameRes = await api.get('/gamification');
      if (gameRes.data) {
        setStreak(gameRes.data.current_streak);
      }
    } catch (error) {
      console.error('Error fetching layout data', error);
    }
  };

  useEffect(() => {
    fetchProgress();

    // Escuchar un evento personalizado para actualizar la barra en tiempo real
    const handleUpdate = () => fetchProgress();
    window.addEventListener('scheduleUpdated', handleUpdate);
    
    return () => window.removeEventListener('scheduleUpdated', handleUpdate);
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="layout-container">
      {/* Sidebar */}
      <aside className="sidebar glass-panel">
        <div className="sidebar-header">
          <h2 className="brand">SmartAgenda</h2>
        </div>
        
        <nav className="sidebar-nav">
          <NavLink to="/profile" className={({ isActive }) => isActive ? "nav-item active" : "nav-item"}>
            <User size={20} />
            <span>Perfil de Usuario</span>
          </NavLink>
          <NavLink to="/work" className={({ isActive }) => isActive ? "nav-item active" : "nav-item"}>
            <Briefcase size={20} />
            <span>Perfil de Trabajo</span>
          </NavLink>
          <NavLink to="/tasks" className={({ isActive }) => isActive ? "nav-item active" : "nav-item"}>
            <CheckSquare size={20} />
            <span>Tareas Fijas</span>
          </NavLink>
          <NavLink to="/agenda" className={({ isActive }) => isActive ? "nav-item active" : "nav-item"}>
            <Calendar size={20} />
            <span>Agenda</span>
          </NavLink>
          <NavLink to="/performance" className={({ isActive }) => isActive ? "nav-item active" : "nav-item"}>
            <BarChart2 size={20} />
            <span>Rendimiento</span>
          </NavLink>
        </nav>

        <div className="sidebar-footer">
          <button onClick={handleLogout} className="btn-logout">
            <LogOut size={20} />
            <span>Cerrar Sesión</span>
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="main-content">
        <header className="topbar glass-panel">
          
          <div className="streak-container" title="Racha de días productivos">
            <Flame size={24} color={streak > 0 ? "#f97316" : "#4b5563"} className={streak > 0 ? "streak-active" : ""} />
            <span className="streak-count" style={{ color: streak > 0 ? "#f97316" : "#4b5563" }}>
              {streak}
            </span>
          </div>

          <div className="progress-container">
            <div className="progress-label">Progreso Diario</div>
            <div className="progress-bar-bg">
              <div className="progress-bar-fill" style={{ width: `${dailyProgress}%` }}></div>
            </div>
          </div>
        </header>
        <div className="content-area fade-in">
          {children}
        </div>
      </main>
    </div>
  );
};

export default Layout;
