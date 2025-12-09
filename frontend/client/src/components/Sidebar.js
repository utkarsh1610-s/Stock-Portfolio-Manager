import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  Drawer,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Box,
  Typography,
  Divider,
  Avatar,
} from '@mui/material';
import {
  Dashboard as DashboardIcon,
  TrendingUp,
  AccountBalanceWallet,
  BusinessCenter,
  Logout,
} from '@mui/icons-material';

function Sidebar({ open, user, onLogout }) {
  const navigate = useNavigate();
  const location = useLocation();

  const menuItems = [
    { text: 'Dashboard', icon: <DashboardIcon />, path: '/' },
    { text: 'Trading', icon: <TrendingUp />, path: '/trading' },
    { text: 'Portfolio', icon: <BusinessCenter />, path: '/portfolio' },
    { text: 'Account', icon: <AccountBalanceWallet />, path: '/account' },
  ];

  const isActive = (path) => location.pathname === path;

  return (
    <Drawer
      variant="permanent"
      sx={{
        width: open ? 280 : 80,
        flexShrink: 0,
        '& .MuiDrawer-paper': {
          width: open ? 280 : 80,
          boxSizing: 'border-box',
          bgcolor: 'background.paper',
          transition: 'width 0.3s',
          overflowX: 'hidden',
          position: 'fixed',
          height: '100vh',
          zIndex: 1200,
        },
      }}
    >
      {/* Logo Section */}
      <Box
        sx={{
          p: 3,
          display: 'flex',
          alignItems: 'center',
          justifyContent: open ? 'flex-start' : 'center',
        }}
      >
        <Avatar
          sx={{
            bgcolor: 'primary.main',
            width: 40,
            height: 40,
          }}
        >
          $
        </Avatar>
        {open && (
          <Typography variant="h6" sx={{ ml: 2, fontWeight: 700 }}>
            Portfolio
          </Typography>
        )}
      </Box>

      <Divider />

      {/* User Info */}
      {open && (
        <Box sx={{ p: 2, bgcolor: 'rgba(99, 102, 241, 0.1)' }}>
          <Typography variant="subtitle2" color="text.secondary">
            Welcome back,
          </Typography>
          <Typography variant="h6" fontWeight={600}>
            {user.full_name}
          </Typography>
          <Typography variant="caption" color="text.secondary">
            @{user.username}
          </Typography>
        </Box>
      )}

      <Divider />

      {/* Navigation Menu */}
      <List sx={{ flex: 1, pt: 2 }}>
        {menuItems.map((item) => (
          <ListItem key={item.text} disablePadding sx={{ px: 1, mb: 0.5 }}>
            <ListItemButton
              onClick={() => navigate(item.path)}
              selected={isActive(item.path)}
              sx={{
                borderRadius: 2,
                '&.Mui-selected': {
                  bgcolor: 'primary.main',
                  color: 'white',
                  '&:hover': {
                    bgcolor: 'primary.dark',
                  },
                  '& .MuiListItemIcon-root': {
                    color: 'white',
                  },
                },
                justifyContent: open ? 'flex-start' : 'center',
              }}
            >
              <ListItemIcon
                sx={{
                  minWidth: open ? 40 : 'auto',
                  color: isActive(item.path) ? 'inherit' : 'text.secondary',
                }}
              >
                {item.icon}
              </ListItemIcon>
              {open && <ListItemText primary={item.text} />}
            </ListItemButton>
          </ListItem>
        ))}
      </List>

      <Divider />

      {/* Logout Button */}
      <List sx={{ pb: 2 }}>
        <ListItem disablePadding sx={{ px: 1 }}>
          <ListItemButton
            onClick={onLogout}
            sx={{
              borderRadius: 2,
              justifyContent: open ? 'flex-start' : 'center',
              '&:hover': {
                bgcolor: 'error.dark',
                color: 'white',
                '& .MuiListItemIcon-root': {
                  color: 'white',
                },
              },
            }}
          >
            <ListItemIcon sx={{ minWidth: open ? 40 : 'auto' }}>
              <Logout />
            </ListItemIcon>
            {open && <ListItemText primary="Logout" />}
          </ListItemButton>
        </ListItem>
      </List>
    </Drawer>
  );
}

export default Sidebar;