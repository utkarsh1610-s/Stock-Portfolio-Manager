// client/src/App.js
import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import Box from '@mui/material/Box';
import { SnackbarProvider } from 'notistack';

import Login from './components/Login';
import Dashboard from './components/Dashboard';
import Trading from './components/Trading';
import Portfolio from './components/Portfolio';
import Account from './components/Account';
import Sidebar from './components/Sidebar';
import Navbar from './components/Navbar';

const darkTheme = createTheme({
  palette: {
    mode: 'dark',
    primary: { main: '#6366f1' },
    secondary: { main: '#ec4899' },
    success: { main: '#10b981' },
    error: { main: '#ef4444' },
    background: {
      default: '#0f172a',
      paper: '#1e293b',
    },
  },
  typography: {
    fontFamily: 'Inter, sans-serif',
    h4: { fontWeight: 700 },
    h5: { fontWeight: 600 },
    h6: { fontWeight: 600 },
  },
  shape: { borderRadius: 12 },
});

function App() {
  const [user, setUser] = useState(null);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  useEffect(() => {
    const storedUser = localStorage.getItem('user');
    if (storedUser) {
      setUser(JSON.parse(storedUser));
    }
  }, []);

  const handleLogin = (userData) => {
    setUser(userData);
    localStorage.setItem('user', JSON.stringify(userData));
  };

  const handleLogout = () => {
    setUser(null);
    localStorage.removeItem('user');
  };

  const toggleSidebar = () => {
    setSidebarOpen(!sidebarOpen);
  };

  const ProtectedRoute = ({ children }) => {
    if (!user) {
      return <Navigate to="/login" replace />;
    }
    return children;
  };

  return (
    <ThemeProvider theme={darkTheme}>
      <CssBaseline />
      <SnackbarProvider 
        maxSnack={3} 
        anchorOrigin={{ vertical: 'top', horizontal: 'right' }}
        autoHideDuration={3000}
      >
        <Router>
          {!user ? (
            <Routes>
              <Route path="/login" element={<Login onLogin={handleLogin} />} />
              <Route path="*" element={<Navigate to="/login" replace />} />
            </Routes>
          ) : (
            <Box sx={{ position: 'relative', minHeight: '100vh' }}>
              <Sidebar open={sidebarOpen} user={user} onLogout={handleLogout} />
              <Box
                component="main"
                sx={{
                  position: 'absolute',
                  left: sidebarOpen ? '280px' : '80px',
                  right: 0,
                  bgcolor: 'background.default',
                  transition: 'left 0.3s',
                  minHeight: '100vh',
                }}
              >
                <Navbar user={user} onToggleSidebar={toggleSidebar} sidebarOpen={sidebarOpen} />
                <Box sx={{ px: 2, py: 2 }}>
                  <Routes>
                    <Route path="/" element={<ProtectedRoute><Dashboard user={user} /></ProtectedRoute>} />
                    <Route path="/trading" element={<ProtectedRoute><Trading user={user} /></ProtectedRoute>} />
                    <Route path="/portfolio" element={<ProtectedRoute><Portfolio user={user} /></ProtectedRoute>} />
                    <Route path="/account" element={<ProtectedRoute><Account user={user} /></ProtectedRoute>} />
                    <Route path="*" element={<Navigate to="/" replace />} />
                  </Routes>
                </Box>
              </Box>
            </Box>
          )}
        </Router>
      </SnackbarProvider>
    </ThemeProvider>
  );
}

export default App;