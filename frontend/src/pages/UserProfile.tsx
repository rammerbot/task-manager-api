import React, { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import { User, Clock, Calendar, Edit2, Save, X } from 'lucide-react';
import './Profile.css';

interface UserData {
  name: string;
  age: number;
  wake_up: string;
  sleep_time: string;
  tasks_days: string;
}

const WEEK_DAYS = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'];

const UserProfile: React.FC = () => {
  const [userData, setUserData] = useState<UserData | null>(null);
  const [isEditing, setIsEditing] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  const [formData, setFormData] = useState({
    name: '',
    age: 0,
    wake_up: '07:00',
    sleep_time: '22:00',
    tasks_days: [] as string[]
  });

  useEffect(() => {
    fetchUserData();
  }, []);

  const fetchUserData = async () => {
    try {
      const res = await api.get('/user_data');
      if (res.data && res.data.length > 0) {
        const data = res.data[0];
        setUserData(data);
        setFormData({
          name: data.name,
          age: data.age,
          wake_up: data.wake_up,
          sleep_time: data.sleep_time,
          tasks_days: data.tasks_days.split(',')
        });
        setIsEditing(false);
      } else {
        setIsEditing(true); // Si no hay datos, forzar edición/creación
      }
    } catch (error) {
      console.error('Error fetching user data', error);
      setIsEditing(true);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCheckbox = (day: string) => {
    setFormData(prev => {
      if (prev.tasks_days.includes(day)) {
        return { ...prev, tasks_days: prev.tasks_days.filter(d => d !== day) };
      }
      return { ...prev, tasks_days: [...prev.tasks_days, day] };
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post('/user_data_form', {
        ...formData,
        wake_up: formData.wake_up + ':00', // Formato que espera time en fastapi
        sleep_time: formData.sleep_time + ':00'
      });
      fetchUserData();
    } catch (error) {
      console.error('Error saving user data', error);
    }
  };

  if (isLoading) return <div>Cargando perfil...</div>;

  return (
    <div className="profile-container fade-in">
      <div className="profile-header">
        <h1 className="profile-title">Perfil de Usuario</h1>
        {!isEditing && userData && (
          <button className="btn-secondary" onClick={() => setIsEditing(true)}>
            <Edit2 size={18} /> Editar Perfil
          </button>
        )}
      </div>

      {isEditing ? (
        <form onSubmit={handleSubmit} className="glass-panel profile-form slide-up">
          <div className="form-grid">
            <div className="form-group">
              <label className="input-label">Nombre</label>
              <input type="text" className="input-field" value={formData.name} onChange={e => setFormData({...formData, name: e.target.value})} required />
            </div>
            <div className="form-group">
              <label className="input-label">Edad</label>
              <input type="number" className="input-field" value={formData.age || ''} onChange={e => setFormData({...formData, age: parseInt(e.target.value)})} required />
            </div>
            <div className="form-group">
              <label className="input-label">Hora de Despertar</label>
              <input type="time" className="input-field" value={formData.wake_up.slice(0,5)} onChange={e => setFormData({...formData, wake_up: e.target.value})} required />
            </div>
            <div className="form-group">
              <label className="input-label">Hora de Dormir</label>
              <input type="time" className="input-field" value={formData.sleep_time.slice(0,5)} onChange={e => setFormData({...formData, sleep_time: e.target.value})} required />
            </div>
          </div>
          
          <div className="form-group" style={{ gridColumn: '1 / -1' }}>
            <label className="input-label">Días Disponibles para Tareas</label>
            <div className="checkbox-group">
              {WEEK_DAYS.map(day => (
                <label key={day} className="checkbox-label">
                  <input type="checkbox" checked={formData.tasks_days.includes(day)} onChange={() => handleCheckbox(day)} />
                  <span>{day}</span>
                </label>
              ))}
            </div>
          </div>

          <div className="form-actions">
            {userData && (
              <button type="button" className="btn-secondary" onClick={() => setIsEditing(false)}>
                <X size={18} /> Cancelar
              </button>
            )}
            <button type="submit" className="btn-primary">
              <Save size={18} /> Guardar Perfil
            </button>
          </div>
        </form>
      ) : (
        <div className="glass-panel profile-card slide-up">
          <div className="data-item">
            <span className="data-label">Nombre</span>
            <div className="data-value"><User size={20} className="text-emerald" /> {userData?.name} ({userData?.age} años)</div>
          </div>
          <div className="data-item">
            <span className="data-label">Ciclo de Sueño</span>
            <div className="data-value"><Clock size={20} /> {userData?.wake_up.slice(0,5)} - {userData?.sleep_time.slice(0,5)}</div>
          </div>
          <div className="data-item">
            <span className="data-label">Días de Actividad</span>
            <div className="data-value" style={{ flexWrap: 'wrap' }}>
              <Calendar size={20} /> 
              {userData?.tasks_days.split(',').join(', ')}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default UserProfile;
