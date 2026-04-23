import React, { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import { Plus, Trash2, Edit2, AlertTriangle, Check } from 'lucide-react';
import './Tasks.css';

interface Task {
  id: number;
  task_name: string;
  task_description: string;
  flexible: number;
  priority: string;
  task_type: string;
  frecuency: string;
}

const FixedTasks: React.FC = () => {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingTaskId, setEditingTaskId] = useState<number | null>(null);
  
  // Para la confirmación de borrado
  const [taskToDelete, setTaskToDelete] = useState<number | null>(null);

  const [formData, setFormData] = useState({
    task_name: '',
    task_description: '',
    flexible: true,
    task_type: 'Hogar',
    priority: 'Media',
    frecuency: 'Semanal'
  });

  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    try {
      const res = await api.get('/fixed_tasks');
      if (res.data) {
        setTasks(res.data);
        if (res.data.length === 0) {
          setShowForm(true); // Redirigir/mostrar form si no hay datos
        }
      }
    } catch (error) {
      console.error('Error fetching tasks', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      if (editingTaskId) {
        await api.put(`/fixed_tasks/${editingTaskId}`, formData);
      } else {
        await api.post('/form_fixed_tasks', formData);
      }
      setShowForm(false);
      setEditingTaskId(null);
      setFormData({
        task_name: '', task_description: '', flexible: true,
        task_type: 'Hogar', priority: 'Media', frecuency: 'Semanal'
      });
      fetchTasks();
    } catch (error: any) {
      alert(error.response?.data?.detail || 'Error al guardar la tarea');
    }
  };

  const handleEditClick = (task: Task) => {
    setFormData({
      task_name: task.task_name,
      task_description: task.task_description,
      flexible: task.flexible === 1,
      task_type: task.task_type,
      priority: task.priority,
      frecuency: task.frecuency
    });
    setEditingTaskId(task.id);
    setShowForm(true);
  };

  const handleDelete = async (id: number) => {
    try {
      await api.delete(`/delete_tasks/${id}`);
      setTaskToDelete(null);
      fetchTasks();
    } catch (error) {
      console.error('Error deleting task', error);
    }
  };

  if (isLoading) return <div>Cargando tareas...</div>;

  return (
    <div className="tasks-container fade-in">
      <div className="tasks-header">
        <h1 className="profile-title">Mis Tareas Fijas</h1>
        {!showForm && (
          <button className="btn-primary" onClick={() => setShowForm(true)}>
            <Plus size={18} /> Agregar Tarea
          </button>
        )}
      </div>

      {tasks.length > 0 && !showForm && (
        <div className="tasks-grid">
          {tasks.map(task => (
            <div key={task.id} className="glass-panel task-card slide-up">
              <div className="task-header">
                <h3 className="task-title">{task.task_name}</h3>
              </div>
              <p className="task-desc">{task.task_description}</p>
              
              <div className="task-badges">
                <span className={`badge priority-${task.priority.toLowerCase()}`}>
                  {task.priority}
                </span>
                <span className="badge">{task.task_type}</span>
                <span className="badge">{task.frecuency}</span>
                {task.flexible === 1 && <span className="badge">Flexible</span>}
              </div>

              <div className="task-actions">
                {taskToDelete === task.id ? (
                  <>
                    <span style={{ fontSize: '0.85rem', color: 'var(--color-error)', margin: 'auto' }}>¿Seguro?</span>
                    <button className="btn-icon delete" onClick={() => handleDelete(task.id)} title="Confirmar">
                      <Check size={18} />
                    </button>
                    <button className="btn-icon" onClick={() => setTaskToDelete(null)} title="Cancelar">
                      X
                    </button>
                  </>
                ) : (
                  <>
                    <button className="btn-icon" title="Editar" onClick={() => handleEditClick(task)}>
                      <Edit2 size={18} />
                    </button>
                    <button className="btn-icon delete" onClick={() => setTaskToDelete(task.id)} title="Eliminar">
                      <Trash2 size={18} />
                    </button>
                  </>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {showForm && (
        <div className="modal-overlay fade-in">
          <div className="modal-content slide-up">
            <h2 style={{ marginBottom: '1.5rem', color: 'var(--color-primary-emerald)' }}>
              {editingTaskId ? 'Editar Tarea' : 'Nueva Tarea'}
            </h2>
            <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div className="form-group">
                <label className="input-label">Nombre</label>
                <input type="text" className="input-field" value={formData.task_name} onChange={e => setFormData({...formData, task_name: e.target.value})} required />
              </div>
              <div className="form-group">
                <label className="input-label">Descripción</label>
                <textarea className="input-field" rows={3} value={formData.task_description} onChange={e => setFormData({...formData, task_description: e.target.value})} required />
              </div>
              
              <div className="form-grid">
                <div className="form-group">
                  <label className="input-label">Tipo</label>
                  <select className="input-field" value={formData.task_type} onChange={e => setFormData({...formData, task_type: e.target.value})}>
                    {['Salud', 'Hogar', 'Estudio', 'Trabajo personal', 'Ocio'].map(t => <option key={t} value={t} style={{color: 'black'}}>{t}</option>)}
                  </select>
                </div>
                <div className="form-group">
                  <label className="input-label">Prioridad</label>
                  <select className="input-field" value={formData.priority} onChange={e => setFormData({...formData, priority: e.target.value})}>
                    {['Baja', 'Media', 'Alta'].map(t => <option key={t} value={t} style={{color: 'black'}}>{t}</option>)}
                  </select>
                </div>
                <div className="form-group">
                  <label className="input-label">Frecuencia</label>
                  <select className="input-field" value={formData.frecuency} onChange={e => setFormData({...formData, frecuency: e.target.value})}>
                    {['Diaria', 'Interdiaria', 'Semanal'].map(t => <option key={t} value={t} style={{color: 'black'}}>{t}</option>)}
                  </select>
                </div>
                <div className="form-group" style={{ display: 'flex', alignItems: 'center', marginTop: '1.5rem' }}>
                  <label className="checkbox-label" style={{ width: '100%' }}>
                    <input type="checkbox" checked={formData.flexible} onChange={e => setFormData({...formData, flexible: e.target.checked})} />
                    <span>Es Flexible</span>
                  </label>
                </div>
              </div>

              <div className="form-actions" style={{ marginTop: '1rem' }}>
                <button type="button" className="btn-secondary" onClick={() => { setShowForm(false); setEditingTaskId(null); }}>Cancelar</button>
                <button type="submit" className="btn-primary">
                  {editingTaskId ? 'Actualizar Tarea' : 'Guardar Tarea'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default FixedTasks;
