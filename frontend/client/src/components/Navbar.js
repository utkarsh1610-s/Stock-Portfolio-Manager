// client/src/components/Navbar.js
import React, { useState, useEffect } from 'react';
import { AppBar, Toolbar, IconButton, Typography, Box, Chip } from '@mui/material';
import { Menu as MenuIcon, Refresh } from '@mui/icons-material';
import { getAccount } from '../services/api';

function Navbar({ user, onToggleSidebar, sidebarOpen }) {
  const [balance, setBalance] = useState(user.cash_balance || 0);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchBalance();
    const interval = setInterval(fetchBalance, 5000);
    return () => clearInterval(interval);
  }, [user.user_id]);

  const fetchBalance = async () => {
    try {
      const response = await getAccount(user.user_id);
      if (response.success) {
        setBalance(response.account.cash_balance);
      }
    } catch (err) {
      console.error('Failed to fetch balance:', err);
    }
  };

  const handleRefresh = async () => {
    setLoading(true);
    await fetchBalance();
    setTimeout(() => setLoading(false), 500);
  };

  return (
    <AppBar
      position="sticky"
      elevation={0}
      sx={{
        bgcolor: 'background.paper',
        borderBottom: '1px solid',
        borderColor: 'divider',
        top: 0,
        zIndex: 1100,
      }}
    >
      <Toolbar sx={{ minHeight: 64, py: 0 }}>
        <IconButton
          edge="start"
          color="inherit"
          onClick={onToggleSidebar}
          sx={{ mr: 2 }}
        >
          <MenuIcon />
        </IconButton>

        <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
          Stock Portfolio Manager
        </Typography>

        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          <Chip
            label={`Balance: $${balance.toFixed(2)}`}
            color="success"
            variant="outlined"
            sx={{
              fontWeight: 600,
              fontSize: '0.9rem',
            }}
          />
          <IconButton 
            color="inherit" 
            onClick={handleRefresh}
            disabled={loading}
            sx={{
              animation: loading ? 'spin 1s linear infinite' : 'none',
              '@keyframes spin': {
                '0%': { transform: 'rotate(0deg)' },
                '100%': { transform: 'rotate(360deg)' },
              },
            }}
          >
            <Refresh />
          </IconButton>
        </Box>
      </Toolbar>
    </AppBar>
  );
}

export default Navbar;