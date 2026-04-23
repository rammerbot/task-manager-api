import React, { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import { Briefcase, Clock, Calendar, Edit2, Save, X, Zap } from 'lucide-react';
import './Profile.css';

interface WorkData {
  work_days: string;
  start_hour: string;
  end_hour: string;
  work_type: string;
  energy_peak_hours: string;
}

const WEEK_DAYS = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'];
const WORK_TYPES = ['Oficina', 'Remoto', 'Mixto'];
const ENERGY_PEAKS = ['Mañana', 'Tarde', 'Noche'];

const WorkProfile: React.FC = () => {
  const [workData, setWorkData] = useState<WorkData | null>(null);
  const [isEditing, setIsEditing] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  const [formData, setFormData] = useState({
    work_days: [] as string[],
    start_hour: '09:00',
    end_hour: '17:00',
    work_type: 'Remoto',
    energy_peak_hours: 'Mañana'
  });

  useEffect(() => {
    fetchWorkData();
  }, []);

  const fetchWorkData = async () => {
    try {
      const res = await api.get('/work_profile');
      if (res.data && res.data.length > 0) {
        const data = res.data[0];
        setWorkData(data);
        setFormData({
          work_days: data.work_days.split(','),
          start_hour: data.start_hour,
          end_hour: data.end_hour,
          work_type: data.work_type,
          energy_peak_hours: data.energy_peak_hours
        });
        setIsEditing(false);
      } else {
        setIsEditing(true);
      }
    } catch (error) {
      console.error('Error fetching work data', error);
      setIsEditing(true);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCheckbox = (day: string) => {
    setFormData(prev => {
      if (prev.work_days.includes(day)) {
        return { ...prev, work_days: prev.work_days.filter(d => d !== day) };
      }
      return { ...prev, work_days: [...prev.work_days, day] };
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post('/form_work', {
        ...formData,
        start_hour: formData.start_hour + ':00',
        end_hour: formData.end_hour + ':00'
      });
      fetchWorkData();
    } catch (error) {
      console.error('Error saving work data', error);
    }
  };

  if (isLoading) return <div>Cargando perfil de trabajo...</div>;

  return (
    <div className="profile-container fade-in">
      <div className="profile-header">
        <h1 className="profile-title">Perfil de Trabajo</h1>
        {!isEditing && workData && (
          <button className="btn-secondary" onClick={() => setIsEditing(true)}>
            <Edit2 size={18} /> Editar Perfil
          </button>
        )}
      </div>

      {isEditing ? (
        <form onSubmit={handleSubmit} className="glass-panel profile-form slide-up">
          <div className="form-grid">
            <div className="form-group">
              <label className="input-label">Tipo de Trabajo</label>
              <select className="input-field" value={formData.work_type} onChange={e => setFormData({...formData, work_type: e.target.value})}>
                {WORK_TYPES.map(t => <option key={t} value={t} style={{ color: "black" }}>{t}</option>)}
              </select>
            </div>
            <div className="form-group">
              <label className="input-label">Pico de Energía</label>
              <select className="input-field" value={formData.energy_peak_hours} onChange={e => setFormData({...formData, energy_peak_hours: e.target.value})}>
                {ENERGY_PEAKS.map(p => <option key={p} value={p} style={{ color: "black" }}>{p}</option>)}
              </select>
            </div>
            <div className="form-group">
              <label className="input-label">Hora de Inicio</label>
              <input type="time" className="input-field" value={formData.start_hour.slice(0,5)} onChange={e => setFormData({...formData, start_hour: e.target.value})} required />
            </div>
            <div className="form-group">
              <label className="input-label">Hora de Fin</label>
              <input type="time" className="input-field" value={formData.end_hour.slice(0,5)} onChange={e => setFormData({...formData, end_hour: e.target.value})} required />
            </div>
          </div>
          
          <div className="form-group" style={{ gridColumn: '1 / -1' }}>
            <label className="input-label">Días Laborables</label>
            <div className="checkbox-group">
              {WEEK_DAYS.map(day => (
                <label key={day} className="checkbox-label">
                  <input type="checkbox" checked={formData.work_days.includes(day)} onChange={() => handleCheckbox(day)} />
                  <span>{day}</span>
                </label>
              ))}
            </div>
          </div>

          <div className="form-actions">
            {workData && (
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
            <span className="data-label">Modalidad</span>
            <div className="data-value"><Briefcase size={20} className="text-emerald" /> {workData?.work_type}</div>
          </div>
          <div className="data-item">
            <span className="data-label">Pico de Energía</span>
            <div className="data-value"><Zap size={20} style={{ color: "var(--color-accent-gold)" }} /> {workData?.energy_peak_hours}</div>
          </div>
          <div className="data-item">
            <span className="data-label">Horario Laboral</span>
            <div className="data-value"><Clock size={20} /> {workData?.start_hour.slice(0,5)} - {workData?.end_hour.slice(0,5)}</div>
          </div>
          <div className="data-item">
            <span className="data-label">Días Laborables</span>
            <div className="data-value" style={{ flexWrap: 'wrap' }}>
              <Calendar size={20} /> 
              {workData?.work_days.split(',').join(', ')}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default WorkProfile;
