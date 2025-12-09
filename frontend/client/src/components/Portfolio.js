import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  CircularProgress,
  Alert,
  Chip,
  Grid,
} from '@mui/material';
import { TrendingUp, TrendingDown } from '@mui/icons-material';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import { getPortfolio, getPortfolioSummary } from '../services/api';

function Portfolio({ user }) {
  const [portfolio, setPortfolio] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchPortfolio();
  }, [user.user_id]);

  const fetchPortfolio = async () => {
    try {
      setLoading(true);
      const [portfolioRes, summaryRes] = await Promise.all([
        getPortfolio(user.user_id),
        getPortfolioSummary(user.user_id),
      ]);

      if (portfolioRes.success) {
        setPortfolio(portfolioRes.portfolio);
      }
      if (summaryRes.success) {
        setSummary(summaryRes);
      }
    } catch (err) {
      setError('Failed to load portfolio');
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

  // Calculate sector allocation for pie chart
  const sectorData = portfolio.reduce((acc, holding) => {
    const existing = acc.find((item) => item.name === holding.sector_name);
    if (existing) {
      existing.value += holding.current_value;
    } else {
      acc.push({
        name: holding.sector_name,
        value: holding.current_value,
      });
    }
    return acc;
  }, []);

  const COLORS = ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#14b8a6'];

  const totalValue = summary?.summary?.current_value || 0;
  const totalInvested = summary?.summary?.total_invested || 0;
  const totalPL = summary?.summary?.total_profit_loss || 0;
  const returnPct = summary?.summary?.total_return_pct || 0;

  return (
    <Box>
      <Typography variant="h4" gutterBottom fontWeight="bold">
        Portfolio
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
        Your complete investment portfolio and holdings
      </Typography>

      {/* Summary Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={4}>
          <Card elevation={0} sx={{ border: '1px solid', borderColor: 'divider' }}>
            <CardContent>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Total Portfolio Value
              </Typography>
              <Typography variant="h4" fontWeight="bold" color="primary">
                ${totalValue.toFixed(2)}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card elevation={0} sx={{ border: '1px solid', borderColor: 'divider' }}>
            <CardContent>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Total Invested
              </Typography>
              <Typography variant="h4" fontWeight="bold">
                ${totalInvested.toFixed(2)}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card elevation={0} sx={{ border: '1px solid', borderColor: 'divider' }}>
            <CardContent>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Total P/L
              </Typography>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Typography
                  variant="h4"
                  fontWeight="bold"
                  sx={{ color: totalPL >= 0 ? 'success.main' : 'error.main' }}
                >
                  {totalPL >= 0 ? '+' : ''}${totalPL.toFixed(2)}
                </Typography>
                {totalPL >= 0 ? (
                  <TrendingUp sx={{ color: 'success.main' }} />
                ) : (
                  <TrendingDown sx={{ color: 'error.main' }} />
                )}
              </Box>
              <Typography
                variant="body2"
                sx={{ color: totalPL >= 0 ? 'success.main' : 'error.main', mt: 0.5 }}
              >
                {returnPct >= 0 ? '+' : ''}
                {returnPct.toFixed(2)}%
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        {/* Holdings Table */}
        <Grid item xs={12} lg={8}>
          <Card elevation={0} sx={{ border: '1px solid', borderColor: 'divider' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom fontWeight="bold">
                Holdings
              </Typography>
              {portfolio.length === 0 ? (
                <Box sx={{ py: 4, textAlign: 'center' }}>
                  <Typography variant="body1" color="text.secondary">
                    No holdings yet. Start trading to build your portfolio!
                  </Typography>
                </Box>
              ) : (
                <TableContainer>
                  <Table>
                    <TableHead>
                      <TableRow>
                        <TableCell>Symbol</TableCell>
                        <TableCell>Company</TableCell>
                        <TableCell align="right">Shares</TableCell>
                        <TableCell align="right">Avg Price</TableCell>
                        <TableCell align="right">Current</TableCell>
                        <TableCell align="right">Value</TableCell>
                        <TableCell align="right">P/L</TableCell>
                        <TableCell align="right">Return %</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {portfolio.map((holding) => {
                        const isProfit = holding.profit_loss_percentage >= 0;
                        return (
                          <TableRow
                            key={holding.ticker_symbol}
                            sx={{
                              '&:hover': {
                                bgcolor: 'action.hover',
                              },
                            }}
                          >
                            <TableCell>
                              <Typography variant="subtitle2" fontWeight={600}>
                                {holding.ticker_symbol}
                              </Typography>
                            </TableCell>
                            <TableCell>
                              <Box>
                                <Typography variant="body2">{holding.company_name}</Typography>
                                <Chip label={holding.sector_name} size="small" sx={{ mt: 0.5 }} />
                              </Box>
                            </TableCell>
                            <TableCell align="right">
                              <Typography variant="body2">{holding.qty_stocks_owned}</Typography>
                            </TableCell>
                            <TableCell align="right">
                              <Typography variant="body2">${holding.avg_buy_price.toFixed(2)}</Typography>
                            </TableCell>
                            <TableCell align="right">
                              <Typography variant="body2" fontWeight={600}>
                                ${holding.current_price.toFixed(2)}
                              </Typography>
                            </TableCell>
                            <TableCell align="right">
                              <Typography variant="body2" fontWeight={600}>
                                ${holding.current_value.toFixed(2)}
                              </Typography>
                            </TableCell>
                            <TableCell align="right">
                              <Typography
                                variant="body2"
                                fontWeight={600}
                                sx={{ color: isProfit ? 'success.main' : 'error.main' }}
                              >
                                {isProfit ? '+' : ''}${holding.unrealized_profit_loss.toFixed(2)}
                              </Typography>
                            </TableCell>
                            <TableCell align="right">
                              <Chip
                                label={`${isProfit ? '+' : ''}${holding.profit_loss_percentage.toFixed(2)}%`}
                                size="small"
                                sx={{
                                  bgcolor: isProfit ? 'rgba(16, 185, 129, 0.1)' : 'rgba(239, 68, 68, 0.1)',
                                  color: isProfit ? 'success.main' : 'error.main',
                                  fontWeight: 600,
                                }}
                              />
                            </TableCell>
                          </TableRow>
                        );
                      })}
                    </TableBody>
                  </Table>
                </TableContainer>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Sector Allocation */}
        <Grid item xs={12} lg={4}>
          <Card elevation={0} sx={{ border: '1px solid', borderColor: 'divider' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom fontWeight="bold">
                Sector Allocation
              </Typography>
              {sectorData.length === 0 ? (
                <Box sx={{ py: 4, textAlign: 'center' }}>
                  <Typography variant="body2" color="text.secondary">
                    No data available
                  </Typography>
                </Box>
              ) : (
                <>
                  <ResponsiveContainer width="100%" height={250}>
                    <PieChart>
                      <Pie
                        data={sectorData}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="value"
                      >
                        {sectorData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip
                        formatter={(value) => `$${value.toFixed(2)}`}
                        contentStyle={{
                          backgroundColor: '#1e293b',
                          border: '1px solid #374151',
                          borderRadius: '8px',
                        }}
                      />
                    </PieChart>
                  </ResponsiveContainer>
                  <Box sx={{ mt: 2 }}>
                    {sectorData.map((sector, index) => (
                      <Box
                        key={sector.name}
                        sx={{
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          py: 1,
                          borderBottom: index < sectorData.length - 1 ? '1px solid' : 'none',
                          borderColor: 'divider',
                        }}
                      >
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <Box
                            sx={{
                              width: 12,
                              height: 12,
                              borderRadius: '50%',
                              bgcolor: COLORS[index % COLORS.length],
                            }}
                          />
                          <Typography variant="body2">{sector.name}</Typography>
                        </Box>
                        <Typography variant="body2" fontWeight={600}>
                          ${sector.value.toFixed(2)}
                        </Typography>
                      </Box>
                    ))}
                  </Box>
                </>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}

export default Portfolio;