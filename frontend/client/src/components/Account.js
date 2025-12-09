// client/src/components/Account.js
import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Button,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  CircularProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
} from '@mui/material';
import {
  AccountBalance,
  TrendingUp,
  TrendingDown,
  Add,
  Remove,
} from '@mui/icons-material';
import { useSnackbar } from 'notistack';
import { getAccount, depositCash, withdrawCash, getTransactions, getDividends } from '../services/api';

function Account({ user }) {
  const { enqueueSnackbar } = useSnackbar();
  const [account, setAccount] = useState(null);
  const [transactions, setTransactions] = useState([]);
  const [dividends, setDividends] = useState([]);
  const [loading, setLoading] = useState(true);

  // Dialog state
  const [dialog, setDialog] = useState({
    open: false,
    type: 'deposit',
    amount: '',
    loading: false,
  });

  useEffect(() => {
    fetchData();
  }, [user.user_id]);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [accountRes, transactionsRes, dividendsRes] = await Promise.all([
        getAccount(user.user_id),
        getTransactions(user.user_id, 10),
        getDividends(user.user_id, 10),
      ]);

      if (accountRes.success) {
        setAccount(accountRes.account);
      }
      if (transactionsRes.success) {
        setTransactions(transactionsRes.transactions);
      }
      if (dividendsRes.success) {
        setDividends(dividendsRes.dividends);
      }
    } catch (err) {
      enqueueSnackbar('Failed to load account data', { variant: 'error' });
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const openDialog = (type) => {
    setDialog({
      open: true,
      type,
      amount: '',
      loading: false,
    });
  };

  const closeDialog = () => {
    setDialog({
      ...dialog,
      open: false,
    });
  };

  const handleTransaction = async () => {
    const amount = parseFloat(dialog.amount);

    if (isNaN(amount) || amount <= 0) {
      enqueueSnackbar('Please enter a valid amount', { variant: 'error' });
      return;
    }

    setDialog({ ...dialog, loading: true });

    try {
      let response;
      if (dialog.type === 'deposit') {
        response = await depositCash(user.user_id, amount);
      } else {
        response = await withdrawCash(user.user_id, amount);
      }

      if (response.success) {
        enqueueSnackbar(
          `${dialog.type === 'deposit' ? 'Deposit' : 'Withdrawal'} successful! New balance: $${response.new_balance.toFixed(2)}`, 
          { variant: 'success' }
        );
        closeDialog();
        fetchData(); // Refresh data
      } else {
        enqueueSnackbar(response.error || 'Transaction failed', { variant: 'error' });
        closeDialog(); // Close dialog on error too
      }
    } catch (err) {
      enqueueSnackbar(err.response?.data?.error || 'Transaction failed', { variant: 'error' });
      closeDialog(); // Close dialog on error too
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '60vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  const cashBalance = account?.cash_balance || 0;

  return (
    <Box>
      <Typography variant="h4" gutterBottom fontWeight="bold">
        Account
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
        Manage your account balance and view transaction history
      </Typography>

      {/* Account Summary */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={6}>
          <Card
            elevation={0}
            sx={{
              border: '1px solid',
              borderColor: 'divider',
              background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.1) 100%)',
            }}
          >
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
                <AccountBalance sx={{ fontSize: 40, color: 'primary.main' }} />
                <Box>
                  <Typography variant="body2" color="text.secondary">
                    Cash Balance
                  </Typography>
                  <Typography variant="h4" fontWeight="bold">
                    ${cashBalance.toFixed(2)}
                  </Typography>
                </Box>
              </Box>
              <Box sx={{ display: 'flex', gap: 2 }}>
                <Button
                  variant="contained"
                  startIcon={<Add />}
                  onClick={() => openDialog('deposit')}
                  fullWidth
                >
                  Deposit
                </Button>
                <Button
                  variant="outlined"
                  startIcon={<Remove />}
                  onClick={() => openDialog('withdraw')}
                  fullWidth
                >
                  Withdraw
                </Button>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={6}>
          <Card elevation={0} sx={{ border: '1px solid', borderColor: 'divider' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom fontWeight="bold">
                Account Details
              </Typography>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', py: 1 }}>
                <Typography variant="body2" color="text.secondary">
                  Account Number
                </Typography>
                <Typography variant="body2" fontWeight={600}>
                  {account?.account_number}
                </Typography>
              </Box>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', py: 1 }}>
                <Typography variant="body2" color="text.secondary">
                  Account Type
                </Typography>
                <Typography variant="body2" fontWeight={600}>
                  {account?.account_type}
                </Typography>
              </Box>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', py: 1 }}>
                <Typography variant="body2" color="text.secondary">
                  Account Holder
                </Typography>
                <Typography variant="body2" fontWeight={600}>
                  {user.full_name}
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        {/* Recent Transactions */}
        <Grid item xs={12} lg={6}>
          <Card elevation={0} sx={{ border: '1px solid', borderColor: 'divider' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom fontWeight="bold">
                Recent Transactions
              </Typography>
              {transactions.length === 0 ? (
                <Box sx={{ py: 4, textAlign: 'center' }}>
                  <Typography variant="body2" color="text.secondary">
                    No transactions yet
                  </Typography>
                </Box>
              ) : (
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>Date</TableCell>
                        <TableCell>Stock</TableCell>
                        <TableCell>Type</TableCell>
                        <TableCell align="right">Shares</TableCell>
                        <TableCell align="right">Amount</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {transactions.map((txn) => (
                        <TableRow key={txn.transact_id}>
                          <TableCell>
                            <Typography variant="caption">
                              {new Date(txn.transact_date).toLocaleDateString()}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2" fontWeight={600}>
                              {txn.ticker_symbol}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={txn.type}
                              size="small"
                              color={txn.type === 'BUY' ? 'success' : 'error'}
                              icon={txn.type === 'BUY' ? <TrendingUp /> : <TrendingDown />}
                            />
                          </TableCell>
                          <TableCell align="right">
                            <Typography variant="body2">{txn.no_of_shares}</Typography>
                          </TableCell>
                          <TableCell align="right">
                            <Typography variant="body2" fontWeight={600}>
                              ${txn.total_amt.toFixed(2)}
                            </Typography>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Recent Dividends */}
        <Grid item xs={12} lg={6}>
          <Card elevation={0} sx={{ border: '1px solid', borderColor: 'divider' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom fontWeight="bold">
                Recent Dividends
              </Typography>
              {dividends.length === 0 ? (
                <Box sx={{ py: 4, textAlign: 'center' }}>
                  <Typography variant="body2" color="text.secondary">
                    No dividends received yet
                  </Typography>
                </Box>
              ) : (
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>Date</TableCell>
                        <TableCell>Stock</TableCell>
                        <TableCell align="right">Shares</TableCell>
                        <TableCell align="right">Per Share</TableCell>
                        <TableCell align="right">Total</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {dividends.map((div) => (
                        <TableRow key={div.dividend_id}>
                          <TableCell>
                            <Typography variant="caption">
                              {new Date(div.received_date).toLocaleDateString()}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2" fontWeight={600}>
                              {div.ticker_symbol}
                            </Typography>
                          </TableCell>
                          <TableCell align="right">
                            <Typography variant="body2">{div.shares_owned}</Typography>
                          </TableCell>
                          <TableCell align="right">
                            <Typography variant="body2">${div.dividend_per_share.toFixed(4)}</Typography>
                          </TableCell>
                          <TableCell align="right">
                            <Typography variant="body2" fontWeight={600} color="success.main">
                              +${div.total_dividend_amt.toFixed(2)}
                            </Typography>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Deposit/Withdraw Dialog */}
      <Dialog open={dialog.open} onClose={closeDialog} maxWidth="sm" fullWidth>
        <DialogTitle>
          {dialog.type === 'deposit' ? 'Deposit Cash' : 'Withdraw Cash'}
        </DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 2 }}>
            <Typography variant="body2" color="text.secondary" gutterBottom>
              Current Balance: ${cashBalance.toFixed(2)}
            </Typography>
            <TextField
              fullWidth
              label="Amount"
              type="number"
              value={dialog.amount}
              onChange={(e) => setDialog({ ...dialog, amount: e.target.value })}
              InputProps={{
                startAdornment: <Typography sx={{ mr: 1 }}>$</Typography>,
              }}
              inputProps={{ min: 0, step: 0.01 }}
              sx={{ mt: 2 }}
              autoFocus
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={closeDialog} disabled={dialog.loading}>
            Cancel
          </Button>
          <Button
            variant="contained"
            onClick={handleTransaction}
            disabled={dialog.loading}
            color={dialog.type === 'deposit' ? 'success' : 'error'}
          >
            {dialog.loading
              ? 'Processing...'
              : dialog.type === 'deposit'
              ? 'Deposit'
              : 'Withdraw'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}

export default Account;