// client/src/components/Trading.js
import React, { useState, useEffect } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  TextField,
  Button,
  Box,
  CircularProgress,
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
} from '@mui/material';
import { TrendingUp, TrendingDown, Search } from '@mui/icons-material';
import { useSnackbar } from 'notistack';
import { getAllStocks, buyStock, sellStock, getAccount } from '../services/api';

function Trading({ user }) {
  const { enqueueSnackbar } = useSnackbar();
  const [stocks, setStocks] = useState([]);
  const [filteredStocks, setFilteredStocks] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);
  const [cashBalance, setCashBalance] = useState(0);

  // Trade dialog state
  const [tradeDialog, setTradeDialog] = useState({
    open: false,
    stock: null,
    type: 'buy',
    quantity: 1,
    loading: false,
  });

  useEffect(() => {
    fetchData();
  }, [user.user_id]);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [stocksRes, accountRes] = await Promise.all([
        getAllStocks(),
        getAccount(user.user_id),
      ]);

      if (stocksRes.success) {
        setStocks(stocksRes.stocks);
        setFilteredStocks(stocksRes.stocks);
      }
      if (accountRes.success) {
        setCashBalance(accountRes.account.cash_balance);
      }
    } catch (err) {
      enqueueSnackbar('Failed to load stocks', { variant: 'error' });
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (e) => {
    const query = e.target.value;
    setSearchQuery(query);

    if (query.trim() === '') {
      setFilteredStocks(stocks);
    } else {
      const filtered = stocks.filter(
        (stock) =>
          stock.ticker_symbol.toLowerCase().includes(query.toLowerCase()) ||
          stock.company_name.toLowerCase().includes(query.toLowerCase())
      );
      setFilteredStocks(filtered);
    }
  };

  const openTradeDialog = (stock, type) => {
    setTradeDialog({
      open: true,
      stock,
      type,
      quantity: 1,
      loading: false,
    });
  };

  const closeTradeDialog = () => {
    setTradeDialog({
      ...tradeDialog,
      open: false,
    });
  };

  const handleTrade = async () => {
    const { stock, type, quantity } = tradeDialog;

    if (quantity <= 0) {
      enqueueSnackbar('Quantity must be positive', { variant: 'error' });
      return;
    }

    setTradeDialog({ ...tradeDialog, loading: true });

    try {
      let response;
      if (type === 'buy') {
        response = await buyStock(user.user_id, stock.company_id, quantity);
      } else {
        response = await sellStock(user.user_id, stock.company_id, quantity);
      }

      if (response.success) {
        enqueueSnackbar(response.message || `${type === 'buy' ? 'Purchase' : 'Sale'} successful!`, { 
          variant: 'success' 
        });
        closeTradeDialog();
        fetchData(); // Refresh data
      } else {
        enqueueSnackbar(response.error || 'Transaction failed', { variant: 'error' });
        setTradeDialog({ ...tradeDialog, loading: false });
      }
    } catch (err) {
      enqueueSnackbar(err.response?.data?.error || 'Transaction failed', { variant: 'error' });
      setTradeDialog({ ...tradeDialog, loading: false });
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '60vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  const totalCost = tradeDialog.stock ? tradeDialog.stock.current_price * tradeDialog.quantity : 0;

  return (
    <Box>
      <Typography variant="h4" gutterBottom fontWeight="bold">
        Trading
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
        Buy and sell stocks from our selection of {stocks.length} companies
      </Typography>

      {/* Cash Balance */}
      <Card elevation={0} sx={{ mb: 3, border: '1px solid', borderColor: 'divider', bgcolor: 'rgba(99, 102, 241, 0.1)' }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Available Cash
          </Typography>
          <Typography variant="h4" fontWeight="bold" color="primary">
            ${cashBalance.toFixed(2)}
          </Typography>
        </CardContent>
      </Card>

      {/* Search Bar */}
      <TextField
        fullWidth
        placeholder="Search stocks by symbol or company name..."
        value={searchQuery}
        onChange={handleSearch}
        InputProps={{
          startAdornment: <Search sx={{ mr: 1, color: 'text.secondary' }} />,
        }}
        sx={{ mb: 3 }}
      />

      {/* Stock List */}
      <Grid container spacing={2}>
        {filteredStocks.map((stock) => (
          <Grid item xs={12} sm={6} md={4} key={stock.company_id}>
            <Card
              elevation={0}
              sx={{
                border: '1px solid',
                borderColor: 'divider',
                transition: 'transform 0.2s, box-shadow 0.2s',
                '&:hover': {
                  transform: 'translateY(-4px)',
                  boxShadow: 4,
                },
              }}
            >
              <CardContent>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
                  <Box>
                    <Typography variant="h6" fontWeight="bold">
                      {stock.ticker_symbol}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {stock.company_name}
                    </Typography>
                  </Box>
                  <Chip label={stock.sector_name} size="small" />
                </Box>

                <Typography variant="h5" fontWeight="bold" color="primary" sx={{ mb: 2 }}>
                  ${stock.current_price.toFixed(2)}
                </Typography>

                <Box sx={{ display: 'flex', gap: 1 }}>
                  <Button
                    fullWidth
                    variant="contained"
                    color="success"
                    startIcon={<TrendingUp />}
                    onClick={() => openTradeDialog(stock, 'buy')}
                  >
                    Buy
                  </Button>
                  <Button
                    fullWidth
                    variant="outlined"
                    color="error"
                    startIcon={<TrendingDown />}
                    onClick={() => openTradeDialog(stock, 'sell')}
                  >
                    Sell
                  </Button>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Trade Dialog */}
      <Dialog open={tradeDialog.open} onClose={closeTradeDialog} maxWidth="sm" fullWidth>
        <DialogTitle>
          {tradeDialog.type === 'buy' ? 'Buy' : 'Sell'} {tradeDialog.stock?.ticker_symbol}
        </DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 2 }}>
            <Typography variant="body2" color="text.secondary" gutterBottom>
              {tradeDialog.stock?.company_name}
            </Typography>
            <Typography variant="h5" fontWeight="bold" color="primary" sx={{ mb: 3 }}>
              ${tradeDialog.stock?.current_price.toFixed(2)} per share
            </Typography>

            <TextField
              fullWidth
              label="Quantity"
              type="number"
              value={tradeDialog.quantity}
              onChange={(e) =>
                setTradeDialog({ ...tradeDialog, quantity: parseInt(e.target.value) || 1 })
              }
              inputProps={{ min: 1 }}
              sx={{ mb: 3 }}
            />

            <Box
              sx={{
                p: 2,
                bgcolor: 'background.default',
                borderRadius: 2,
                border: '1px solid',
                borderColor: 'divider',
              }}
            >
              <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                <Typography variant="body2">Price per share:</Typography>
                <Typography variant="body2" fontWeight={600}>
                  ${tradeDialog.stock?.current_price.toFixed(2)}
                </Typography>
              </Box>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                <Typography variant="body2">Quantity:</Typography>
                <Typography variant="body2" fontWeight={600}>
                  {tradeDialog.quantity}
                </Typography>
              </Box>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', pt: 1, borderTop: '1px solid', borderColor: 'divider' }}>
                <Typography variant="subtitle1" fontWeight="bold">
                  Total:
                </Typography>
                <Typography variant="subtitle1" fontWeight="bold" color="primary">
                  ${totalCost.toFixed(2)}
                </Typography>
              </Box>
            </Box>

            {tradeDialog.type === 'buy' && totalCost > cashBalance && (
              <Box sx={{ mt: 2, p: 2, bgcolor: 'rgba(239, 68, 68, 0.1)', borderRadius: 1 }}>
                <Typography variant="body2" color="error">
                  ⚠️ Insufficient funds. You need ${(totalCost - cashBalance).toFixed(2)} more.
                </Typography>
              </Box>
            )}
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={closeTradeDialog} disabled={tradeDialog.loading}>
            Cancel
          </Button>
          <Button
            variant="contained"
            onClick={handleTrade}
            disabled={tradeDialog.loading || (tradeDialog.type === 'buy' && totalCost > cashBalance)}
            color={tradeDialog.type === 'buy' ? 'success' : 'error'}
          >
            {tradeDialog.loading ? 'Processing...' : tradeDialog.type === 'buy' ? 'Buy Now' : 'Sell Now'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}

export default Trading;