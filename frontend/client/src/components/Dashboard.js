import React, { useState, useEffect } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  CircularProgress,
  Alert,
} from '@mui/material';
import {
  TrendingUp,
  TrendingDown,
  AccountBalance,
  ShowChart,
} from '@mui/icons-material';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { getPortfolioSummary, getPortfolio, getTransactions } from '../services/api';

function Dashboard({ user }) {
  const [summary, setSummary] = useState(null);
  const [portfolio, setPortfolio] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchData();
  }, [user.user_id]);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [summaryRes, portfolioRes] = await Promise.all([
        getPortfolioSummary(user.user_id),
        getPortfolio(user.user_id),
      ]);

      if (summaryRes.success) {
        setSummary(summaryRes);
      }
      if (portfolioRes.success) {
        setPortfolio(portfolioRes.portfolio);
      }
    } catch (err) {
      setError('Failed to load dashboard data');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '60vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return <Alert severity="error">{error}</Alert>;
  }

  const totalValue = summary?.total_account_value || 0;
  const portfolioValue = summary?.summary?.current_value || 0;
  const cashBalance = summary?.cash_balance || 0;
  const profitLoss = summary?.summary?.total_profit_loss || 0;
  const returnPct = summary?.summary?.total_return_pct || 0;

  // Stats cards data
  const statsCards = [
    {
      title: 'Total Account Value',
      value: `$${totalValue.toFixed(2)}`,
      icon: <AccountBalance sx={{ fontSize: 40 }} />,
      color: '#6366f1',
    },
    {
      title: 'Portfolio Value',
      value: `$${portfolioValue.toFixed(2)}`,
      icon: <ShowChart sx={{ fontSize: 40 }} />,
      color: '#10b981',
    },
    {
      title: 'Cash Balance',
      value: `$${cashBalance.toFixed(2)}`,
      icon: <AccountBalance sx={{ fontSize: 40 }} />,
      color: '#f59e0b',
    },
    {
      title: 'Total P/L',
      value: `${profitLoss >= 0 ? '+' : ''}$${profitLoss.toFixed(2)}`,
      subtitle: `${returnPct >= 0 ? '+' : ''}${returnPct.toFixed(2)}%`,
      icon: profitLoss >= 0 ? <TrendingUp sx={{ fontSize: 40 }} /> : <TrendingDown sx={{ fontSize: 40 }} />,
      color: profitLoss >= 0 ? '#10b981' : '#ef4444',
    },
  ];

  // Mock data for portfolio performance chart
  const chartData = [
    { date: 'Day 1', value: 10000 },
    { date: 'Day 2', value: 10200 },
    { date: 'Day 3', value: 10100 },
    { date: 'Day 4', value: 10400 },
    { date: 'Day 5', value: totalValue },
  ];

  return (
    <Box>
      <Typography variant="h4" gutterBottom fontWeight="bold">
        Dashboard
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
        Welcome back, {user.full_name}! Here's your portfolio overview.
      </Typography>

      {/* Stats Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {statsCards.map((card, index) => (
          <Grid item xs={12} sm={6} md={3} key={index}>
            <Card
              elevation={0}
              sx={{
                bgcolor: 'background.paper',
                border: '1px solid',
                borderColor: 'divider',
                transition: 'transform 0.2s, box-shadow 0.2s',
                '&:hover': {
                  transform: 'translateY(-4px)',
                  boxShadow: `0 4px 20px ${card.color}40`,
                },
              }}
            >
              <CardContent>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <Box>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      {card.title}
                    </Typography>
                    <Typography variant="h5" fontWeight="bold" sx={{ color: card.color }}>
                      {card.value}
                    </Typography>
                    {card.subtitle && (
                      <Typography variant="body2" sx={{ color: card.color, mt: 0.5 }}>
                        {card.subtitle}
                      </Typography>
                    )}
                  </Box>
                  <Box sx={{ color: card.color, opacity: 0.7 }}>{card.icon}</Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Portfolio Performance Chart */}
      <Card elevation={0} sx={{ mb: 4, border: '1px solid', borderColor: 'divider' }}>
        <CardContent>
          <Typography variant="h6" gutterBottom fontWeight="bold">
            Portfolio Performance
          </Typography>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="date" stroke="#9ca3af" />
              <YAxis stroke="#9ca3af" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1e293b',
                  border: '1px solid #374151',
                  borderRadius: '8px',
                }}
              />
              <Line type="monotone" dataKey="value" stroke="#6366f1" strokeWidth={2} dot={{ fill: '#6366f1' }} />
            </LineChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      {/* Top Holdings */}
      <Card elevation={0} sx={{ border: '1px solid', borderColor: 'divider' }}>
        <CardContent>
          <Typography variant="h6" gutterBottom fontWeight="bold">
            Top Holdings
          </Typography>
          {portfolio.length === 0 ? (
            <Typography variant="body2" color="text.secondary">
              No holdings yet. Start trading to build your portfolio!
            </Typography>
          ) : (
            <Box>
              {portfolio.slice(0, 5).map((holding, index) => (
                <Box
                  key={index}
                  sx={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    py: 2,
                    borderBottom: index < 4 ? '1px solid' : 'none',
                    borderColor: 'divider',
                  }}
                >
                  <Box>
                    <Typography variant="subtitle1" fontWeight={600}>
                      {holding.ticker_symbol}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {holding.company_name}
                    </Typography>
                  </Box>
                  <Box sx={{ textAlign: 'right' }}>
                    <Typography variant="subtitle1" fontWeight={600}>
                      ${holding.current_value.toFixed(2)}
                    </Typography>
                    <Typography
                      variant="caption"
                      sx={{
                        color: holding.profit_loss_percentage >= 0 ? 'success.main' : 'error.main',
                      }}
                    >
                      {holding.profit_loss_percentage >= 0 ? '+' : ''}
                      {holding.profit_loss_percentage.toFixed(2)}%
                    </Typography>
                  </Box>
                </Box>
              ))}
            </Box>
          )}
        </CardContent>
      </Card>
    </Box>
  );
}

export default Dashboard;