import React, { useState, useEffect } from 'react';
import { useNavigate, Link as RouterLink, useLocation } from 'react-router-dom';
import {
  Container,
  Paper,
  Typography,
  TextField,
  Button,
  Box,
  Link,
  Alert,
  Grid,
  IconButton,
  InputAdornment,
  Card,
  CardContent,
  Divider,
  Fade,
} from '@mui/material';
import { useAuth } from '../contexts/AuthContext';
import { ArrowBack, Visibility, VisibilityOff, LockOutlined, Person } from '@mui/icons-material';

const Login = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const { login } = useAuth();

  useEffect(() => {
    // Check for success message from registration
    if (location.state?.message) {
      setSuccess(location.state.message);
      // Clear the state to prevent showing the message again on refresh
      window.history.replaceState({}, document.title);
    }
  }, [location]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setLoading(true);

    try {
      const result = await login(username, password);
      
      if (result.success) {
        // Login successful, navigate to chatbot
        navigate('/chatbot');
      } else {
        setError(result.message);
      }
    } catch (err) {
      setError('An error occurred during login');
    } finally {
      setLoading(false);
    }
  };

  const handleClickShowPassword = () => {
    setShowPassword(!showPassword);
  };

  return (
    <Fade in={true} timeout={800}>
      <Box
        sx={{
          minHeight: '100vh',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
          py: 4,
        }}
      >
        <Container maxWidth="sm">
          <IconButton 
            aria-label="back to home"
            onClick={() => navigate('/')}
            sx={{ 
              position: 'absolute', 
              top: 20, 
              left: 20,
              bgcolor: 'rgba(255,255,255,0.8)',
              '&:hover': {
                bgcolor: 'rgba(255,255,255,0.9)',
              }
            }}
          >
            <ArrowBack />
          </IconButton>
          
          <Card
            elevation={6}
            sx={{
              borderRadius: 4,
              overflow: 'hidden',
              boxShadow: '0 8px 40px rgba(0,0,0,0.12)',
            }}
          >
            <CardContent sx={{ p: 0 }}>
              <Grid container>
                <Grid
                  item
                  xs={12}
                  md={5}
                  sx={{
                    background: 'linear-gradient(135deg, #1976d2 0%, #9c27b0 100%)',
                    color: 'white',
                    display: { xs: 'none', md: 'flex' },
                    flexDirection: 'column',
                    justifyContent: 'center',
                    p: 4,
                    position: 'relative',
                    '&::after': {
                      content: '""',
                      position: 'absolute',
                      top: 0,
                      left: 0,
                      right: 0,
                      bottom: 0,
                      backgroundImage: 'url("https://www.transparenttextures.com/patterns/cubes.png")',
                      opacity: 0.2,
                    }
                  }}
                >
                  <Box sx={{ position: 'relative', zIndex: 1 }}>
                    <Typography variant="h4" component="h1" fontWeight={700} gutterBottom>
                      Welcome Back!
                    </Typography>
                    <Typography variant="body1" sx={{ mb: 3, opacity: 0.9 }}>
                      Log in to access your personalized music recommendations based on your mood.
                    </Typography>
                    <Box component="img" src="https://cdn-icons-png.flaticon.com/512/3844/3844724.png" alt="Music" 
                      sx={{ width: 100, height: 100, opacity: 0.9, mt: 2 }} />
                  </Box>
                </Grid>
                
                <Grid item xs={12} md={7}>
                  <Box sx={{ p: 4 }}>
                    <Typography
                      variant="h4"
                      component="h1"
                      align="center"
                      gutterBottom
                      fontWeight={600}
                      sx={{ mb: 3, display: { xs: 'block', md: 'none' } }}
                    >
                      Log In
                    </Typography>
                    
                    {error && (
                      <Alert severity="error" sx={{ mb: 3, borderRadius: 2 }}>
                        {error}
                      </Alert>
                    )}

                    {success && (
                      <Alert severity="success" sx={{ mb: 3, borderRadius: 2 }}>
                        {success}
                      </Alert>
                    )}

                    <form onSubmit={handleSubmit}>
                      <TextField
                        fullWidth
                        label="Username"
                        variant="outlined"
                        margin="normal"
                        value={username}
                        onChange={(e) => setUsername(e.target.value)}
                        disabled={loading}
                        required
                        placeholder="Enter your username"
                        InputProps={{
                          startAdornment: (
                            <InputAdornment position="start">
                              <Person color="primary" />
                            </InputAdornment>
                          ),
                        }}
                        sx={{ 
                          mb: 2,
                          '& .MuiOutlinedInput-root': {
                            borderRadius: 2
                          }
                        }}
                      />
                      
                      <TextField
                        fullWidth
                        label="Password"
                        type={showPassword ? 'text' : 'password'}
                        variant="outlined"
                        margin="normal"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        disabled={loading}
                        required
                        placeholder="Enter your password"
                        InputProps={{
                          startAdornment: (
                            <InputAdornment position="start">
                              <LockOutlined color="primary" />
                            </InputAdornment>
                          ),
                          endAdornment: (
                            <InputAdornment position="end">
                              <IconButton
                                aria-label="toggle password visibility"
                                onClick={handleClickShowPassword}
                                edge="end"
                              >
                                {showPassword ? <VisibilityOff /> : <Visibility />}
                              </IconButton>
                            </InputAdornment>
                          ),
                        }}
                        sx={{ 
                          mb: 3,
                          '& .MuiOutlinedInput-root': {
                            borderRadius: 2
                          }
                        }}
                      />
                      
                      <Button
                        fullWidth
                        variant="contained"
                        color="primary"
                        type="submit"
                        disabled={loading}
                        sx={{ 
                          py: 1.5, 
                          borderRadius: 2,
                          fontWeight: 600,
                          boxShadow: '0 4px 14px 0 rgba(25, 118, 210, 0.39)',
                          transition: 'all 0.2s',
                          '&:hover': {
                            transform: 'translateY(-2px)',
                            boxShadow: '0 6px 20px rgba(25, 118, 210, 0.45)',
                          }
                        }}
                      >
                        {loading ? 'Logging in...' : 'Login'}
                      </Button>
                      
                      <Divider sx={{ my: 3 }}>
                        <Typography variant="body2" color="text.secondary">
                          OR
                        </Typography>
                      </Divider>
                      
                      <Box sx={{ textAlign: 'center' }}>
                        <Typography variant="body2" sx={{ mb: 1 }}>
                          Don't have an account?{' '}
                          <Link component={RouterLink} to="/register" underline="hover" fontWeight={600} color="primary.main">
                            Register here
                          </Link>
                        </Typography>
                        
                        <Button
                          variant="outlined"
                          color="primary"
                          onClick={() => navigate('/')}
                          sx={{ mt: 1, borderRadius: 2 }}
                          startIcon={<ArrowBack />}
                        >
                          Back to Home
                        </Button>
                      </Box>
                    </form>
                  </Box>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Container>
      </Box>
    </Fade>
  );
};

export default Login; 