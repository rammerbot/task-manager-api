import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import PrivateRoute from './components/PrivateRoute';
import Login from './pages/Login';

import UserProfile from './pages/UserProfile';
import WorkProfile from './pages/WorkProfile';
import FixedTasks from './pages/FixedTasks';
import Agenda from './pages/Agenda';
import Performance from './pages/Performance';

const App: React.FC = () => {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          <Route path="/login" element={<Login />} />
          
          <Route element={<PrivateRoute />}>
            <Route path="/profile" element={<UserProfile />} />
            <Route path="/work" element={<WorkProfile />} />
            <Route path="/tasks" element={<FixedTasks />} />
            <Route path="/agenda" element={<Agenda />} />
            <Route path="/performance" element={<Performance />} />
          </Route>
          
          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      </Router>
    </AuthProvider>
  );
};

export default App;
