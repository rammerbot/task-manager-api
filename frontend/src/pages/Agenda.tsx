import React, { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import { Clock, CheckCircle2, XCircle, RefreshCw } from 'lucide-react';
import './Agenda.css';

interface ScheduledTask {
  id: number;
  task_id: number;
  task_name: string;
  date: string;
  start_time: string;
  end_time: string;
  status: string;
}

const Agenda: React.FC = () => {
  const [schedule, setSchedule] = useState<ScheduledTask[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isRegenerating, setIsRegenerating] = useState(false);
  const [selectedDate, setSelectedDate] = useState<string>('');

  useEffect(() => {
    fetchSchedule();
  }, []);

  const fetchSchedule = async () => {
    try {
      const res = await api.get('/schedule');
      const data: ScheduledTask[] = res.data;
      
      // Ordenar por fecha y luego por hora
      data.sort((a, b) => {
        if (a.date !== b.date) return a.date.localeCompare(b.date);
        return a.start_time.localeCompare(b.start_time);
      });

      setSchedule(data);
      if (data.length > 0 && !selectedDate) {
        // Obtener la fecha de hoy en formato YYYY-MM-DD (hora local)
        const today = new Date();
        const yyyy = today.getFullYear();
        const mm = String(today.getMonth() + 1).padStart(2, '0');
        const dd = String(today.getDate()).padStart(2, '0');
        const todayStr = `${yyyy}-${mm}-${dd}`;

        // Verificar si hay tareas agendadas para hoy
        const hasToday = data.some(t => t.date === todayStr);

        if (hasToday) {
          setSelectedDate(todayStr);
        } else {
          setSelectedDate(data[0].date);
        }
      }
    } catch (error) {
      console.error('Error fetching schedule', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleStatusChange = async (taskId: number, newStatus: string) => {
    const actionText = newStatus === 'Completada' ? 'completada' : 'no realizada';
    if (!window.confirm(`¿Estás seguro de marcar esta tarea como ${actionText}? No podrás cambiar esto después.`)) {
      return;
    }

    try {
      await api.put(`/schedule/${taskId}/status`, { status: newStatus });
      fetchSchedule(); // Refrescar para ver los cambios
      window.dispatchEvent(new Event('scheduleUpdated')); // 🔥 Avisar al Layout que actualice la barra
    } catch (error) {
      console.error('Error updating status', error);
    }
  };

  const handleRegenerate = async () => {
    setIsRegenerating(true);
    try {
      await api.post('/regenerate_schedule');
      fetchSchedule();
    } catch (error: any) {
      alert(error.response?.data?.detail || 'Error regenerando la agenda.');
    } finally {
      setIsRegenerating(false);
    }
  };

  if (isLoading) return <div>Cargando tu agenda...</div>;

  // Agrupar por fechas disponibles para las "Pestañas (Tabs)"
  const availableDates = Array.from(new Set(schedule.map(t => t.date)));
  const tasksForSelectedDate = schedule.filter(t => t.date === selectedDate);

  return (
    <div className="agenda-container fade-in">
      <div className="agenda-header">
        <h1 className="profile-title">Mi Agenda</h1>
        <button 
          className="btn-primary" 
          onClick={handleRegenerate} 
          disabled={isRegenerating}
          style={{ background: 'var(--color-secondary-blue)' }}
        >
          <RefreshCw size={18} className={isRegenerating ? "spin" : ""} /> 
          {isRegenerating ? 'Generando...' : 'Reorganizar IA'}
        </button>
      </div>

      {availableDates.length === 0 ? (
        <div className="glass-panel" style={{ textAlign: 'center', padding: '3rem' }}>
          <p style={{ color: 'var(--color-text-muted)', marginBottom: '1rem' }}>No tienes tareas agendadas.</p>
          <button className="btn-primary" onClick={handleRegenerate} disabled={isRegenerating}>
            Generar Agenda Inteligente
          </button>
        </div>
      ) : (
        <>
          {/* Días de la semana */}
          <div className="days-tabs">
            {availableDates.map(date => {
              const dateObj = new Date(date + 'T00:00:00'); // Evitar timezone offset
              const dateStr = dateObj.toLocaleDateString('es-ES', { weekday: 'long', day: 'numeric', month: 'short' });
              return (
                <div 
                  key={date} 
                  className={`day-tab ${selectedDate === date ? 'active' : ''}`}
                  onClick={() => setSelectedDate(date)}
                >
                  {dateStr.charAt(0).toUpperCase() + dateStr.slice(1)}
                </div>
              );
            })}
          </div>

          {/* Línea de tiempo (Timeline) */}
          <div className="timeline slide-up">
            {tasksForSelectedDate.map(task => {
              const cssStatus = task.status.replace(/\s+/g, '');
              
              // Verificar si la tarea es en el futuro
              const taskDateTime = new Date(`${task.date}T${task.start_time}`);
              const isFuture = taskDateTime > new Date();

              return (
                <div key={task.id} className={`glass-panel timeline-item status-${cssStatus}`}>
                  <div className="timeline-time">
                    <Clock size={16} />
                    {task.start_time.slice(0,5)} - {task.end_time.slice(0,5)}
                  </div>
                  <div className="timeline-content">
                    <h3 className="timeline-title">{task.task_name}</h3>
                    
                    <div className="timeline-actions">
                      {task.status === 'Pendiente' && !isFuture && (
                        <>
                          <button className="btn-icon" style={{ color: 'var(--color-success)' }} onClick={() => handleStatusChange(task.id, 'Completada')} title="Completar">
                            <CheckCircle2 size={24} />
                          </button>
                          <button className="btn-icon delete" onClick={() => handleStatusChange(task.id, 'No realizada')} title="Fallar">
                            <XCircle size={24} />
                          </button>
                        </>
                      )}
                      {task.status === 'Pendiente' && isFuture && (
                        <span className="badge priority-media" style={{ opacity: 0.7 }}>
                          Próximamente
                        </span>
                      )}
                      {task.status !== 'Pendiente' && (
                        <span className={`badge ${task.status === 'Completada' ? 'priority-baja' : 'priority-alta'}`}>
                          {task.status}
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </>
      )}
    </div>
  );
};

export default Agenda;
