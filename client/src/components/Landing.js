import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Container,
  Box,
  Typography,
  Button,
  Grid,
  Paper,
  useTheme,
  Card,
  CardContent,
  CardMedia,
  Fade,
  Zoom,
  Stack,
} from '@mui/material';
import MusicNoteIcon from '@mui/icons-material/MusicNote';
import SentimentSatisfiedAltIcon from '@mui/icons-material/SentimentSatisfiedAlt';
import ChatIcon from '@mui/icons-material/Chat';
import HeadphonesIcon from '@mui/icons-material/Headphones';

const Landing = () => {
  const navigate = useNavigate();
  const theme = useTheme();

  const features = [
    {
      icon: <MusicNoteIcon sx={{ fontSize: 50, color: theme.palette.primary.main }} />,
      title: 'Music Recommendations',
      description: 'Get personalized song suggestions based on your mood and preferences.',
      bgColor: 'rgba(25, 118, 210, 0.05)',
    },
    {
      icon: <SentimentSatisfiedAltIcon sx={{ fontSize: 50, color: theme.palette.secondary.main }} />,
      title: 'Mood Analysis',
      description: 'Our AI analyzes your text, voice, and video to understand your mood.',
      bgColor: 'rgba(156, 39, 176, 0.05)',
    },
    {
      icon: <ChatIcon sx={{ fontSize: 50, color: theme.palette.success.main }} />,
      title: 'Interactive Chat',
      description: 'Chat naturally with our AI to discover the perfect music for your mood.',
      bgColor: 'rgba(46, 125, 50, 0.05)',
    },
  ];

  const testimonials = [
    {
      quote: "This app understands my mood better than my friends do! The song recommendations are always on point.",
      name: "Sarah J.",
      role: "Music Lover"
    },
    {
      quote: "I use this daily to find the perfect soundtrack for my workday. It's like having a personal DJ.",
      name: "Mike T.",
      role: "Software Developer"
    },
    {
      quote: "The mood detection is incredibly accurate. I'm always surprised by how well it reads my emotions.",
      name: "Elena R.",
      role: "Student"
    }
  ];

  return (
    <Box sx={{ 
      minHeight: '100vh', 
      bgcolor: 'background.default',
      overflowX: 'hidden'
    }}>
      {/* Hero Section with gradient background */}
      <Box
        sx={{
          background: 'linear-gradient(135deg, #1976d2 0%, #9c27b0 100%)',
          color: 'white',
          py: { xs: 8, md: 12 },
          mb: 8,
          position: 'relative',
          overflow: 'hidden',
        }}
      >
        {/* Animated music notes background */}
        <Box sx={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          opacity: 0.1,
          zIndex: 0,
          background: 'url("https://www.transparenttextures.com/patterns/music.png")',
        }} />
        
        <Container maxWidth="lg" sx={{ position: 'relative', zIndex: 1 }}>
          <Grid container spacing={4} alignItems="center">
            <Grid item xs={12} md={6}>
              <Fade in={true} timeout={1000}>
                <Box>
                  <Typography 
                    variant="h2" 
                    component="h1" 
                    gutterBottom
                    sx={{ 
                      fontWeight: 700,
                      textShadow: '0px 2px 4px rgba(0,0,0,0.25)',
                      fontSize: { xs: '2.5rem', md: '3.5rem' }
                    }}
                  >
                    Emotional detection chatbot
                  </Typography>
                  <Typography 
                    variant="h5" 
                    sx={{ 
                      mb: 4,
                      fontWeight: 300,
                      lineHeight: 1.5,
                      opacity: 0.9
                    }}
                  >
                    Discover the perfect music for your mood through AI-powered recommendations
                  </Typography>
                  <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2}>
                    <Button
                      variant="contained"
                      color="secondary"
                      size="large"
                      onClick={() => navigate('/register')}
                      sx={{ 
                        py: 1.5, 
                        px: 4, 
                        fontSize: '1rem',
                        fontWeight: 600,
                        borderRadius: 2,
                        boxShadow: '0 4px 14px 0 rgba(156, 39, 176, 0.4)',
                        transition: 'all 0.3s',
                        '&:hover': {
                          transform: 'translateY(-2px)',
                          boxShadow: '0 6px 20px rgba(156, 39, 176, 0.6)',
                        }
                      }}
                    >
                      Get Started
                    </Button>
                    <Button
                      variant="outlined"
                      color="inherit"
                      size="large"
                      onClick={() => navigate('/login')}
                      sx={{ 
                        py: 1.5, 
                        px: 4, 
                        fontSize: '1rem',
                        borderWidth: 2,
                        borderRadius: 2,
                        '&:hover': {
                          borderWidth: 2,
                          backgroundColor: 'rgba(255,255,255,0.1)'
                        }
                      }}
                    >
                      Login
                    </Button>
                  </Stack>
                </Box>
              </Fade>
            </Grid>
            <Grid item xs={12} md={6} sx={{ display: { xs: 'none', md: 'flex' } }}>
              <Zoom in={true} timeout={1500}>
                <Box 
                  component="img" 
                  src="https://images.unsplash.com/photo-1514525253161-7a46d19cd819?auto=format&fit=crop&q=80&w=1000" 
                  alt="Music visualization"
                  sx={{
                    width: '100%',
                    maxHeight: 400,
                    objectFit: 'cover',
                    borderRadius: 4,
                    boxShadow: '0 16px 40px rgba(0,0,0,0.25)'
                  }}
                />
              </Zoom>
            </Grid>
          </Grid>
        </Container>
      </Box>

      {/* Features Section */}
      <Container maxWidth="lg" sx={{ mb: 10 }}>
        <Typography 
          variant="h3" 
          component="h2" 
          align="center" 
          gutterBottom
          sx={{
            fontWeight: 700,
            mb: 6,
            position: 'relative',
            '&:after': {
              content: '""',
              display: 'block',
              width: '80px',
              height: '4px',
              backgroundColor: theme.palette.primary.main,
              margin: '16px auto',
              borderRadius: '2px'
            }
          }}
        >
          Features
        </Typography>
        <Grid container spacing={4}>
          {features.map((feature, index) => (
            <Grid item xs={12} md={4} key={index}>
              <Zoom in={true} timeout={1000 + (index * 300)}>
                <Card
                  sx={{
                    height: '100%',
                    display: 'flex',
                    flexDirection: 'column',
                    borderRadius: 3,
                    transition: 'transform 0.3s, box-shadow 0.3s',
                    overflow: 'hidden',
                    boxShadow: '0 8px 20px rgba(0,0,0,0.08)',
                    bgcolor: feature.bgColor,
                    '&:hover': {
                      transform: 'translateY(-8px)',
                      boxShadow: '0 16px 30px rgba(0,0,0,0.12)',
                    },
                  }}
                >
                  <CardContent sx={{ p: 4, flexGrow: 1, textAlign: 'center' }}>
                    <Box sx={{ mb: 2 }}>
                      {feature.icon}
                    </Box>
                    <Typography variant="h5" component="h3" gutterBottom fontWeight={600}>
                      {feature.title}
                    </Typography>
                    <Typography color="text.secondary" sx={{ fontSize: '1.05rem' }}>
                      {feature.description}
                    </Typography>
                  </CardContent>
                </Card>
              </Zoom>
            </Grid>
          ))}
        </Grid>
      </Container>

      {/* Testimonials Section */}
      <Box sx={{ bgcolor: 'grey.50', py: 10 }}>
        <Container maxWidth="lg">
          <Typography 
            variant="h3" 
            component="h2" 
            align="center" 
            gutterBottom
            sx={{
              fontWeight: 700,
              mb: 6,
              position: 'relative',
              '&:after': {
                content: '""',
                display: 'block',
                width: '80px',
                height: '4px',
                backgroundColor: theme.palette.secondary.main,
                margin: '16px auto',
                borderRadius: '2px'
              }
            }}
          >
            What Our Users Say
          </Typography>
          <Grid container spacing={4}>
            {testimonials.map((testimonial, index) => (
              <Grid item xs={12} md={4} key={index}>
                <Fade in={true} timeout={1000 + (index * 300)}>
                  <Card sx={{ 
                    p: 3, 
                    height: '100%', 
                    display: 'flex', 
                    flexDirection: 'column',
                    borderRadius: 3,
                    boxShadow: '0 6px 16px rgba(0,0,0,0.07)',
                  }}>
                    <CardContent>
                      <Typography 
                        variant="body1" 
                        sx={{ 
                          mb: 3, 
                          fontStyle: 'italic',
                          position: 'relative',
                        }}
                      >
                        {testimonial.quote}
                      </Typography>
                      <Box sx={{ mt: 'auto' }}>
                        <Typography variant="h6">{testimonial.name}</Typography>
                        <Typography variant="body2" color="text.secondary">
                          {testimonial.role}
                        </Typography>
                      </Box>
                    </CardContent>
                  </Card>
                </Fade>
              </Grid>
            ))}
          </Grid>
        </Container>
      </Box>

      {/* Call to Action */}
      <Box sx={{ py: 10 }}>
        <Container maxWidth="md">
          <Fade in={true} timeout={1000}>
            <Paper
              elevation={0}
              sx={{
                p: { xs: 4, md: 6 },
                textAlign: 'center',
                borderRadius: 4,
                background: 'linear-gradient(135deg, #673ab7 0%, #3f51b5 100%)',
                color: 'white',
                boxShadow: '0 12px 30px rgba(103, 58, 183, 0.3)',
                position: 'relative',
                overflow: 'hidden',
              }}
            >
              <Box sx={{
                position: 'absolute',
                top: 0,
                left: 0,
                right: 0,
                bottom: 0,
                opacity: 0.1,
                background: 'url("https://www.transparenttextures.com/patterns/cubes.png")',
              }} />
              
              <Box sx={{ position: 'relative', zIndex: 1 }}>
                <HeadphonesIcon sx={{ fontSize: 60, mb: 2, opacity: 0.9 }} />
                <Typography variant="h3" component="h2" gutterBottom fontWeight={700}>
                  Ready to Discover Your Mood Music?
                </Typography>
                <Typography variant="h6" sx={{ mb: 4, fontWeight: 400, opacity: 0.9 }}>
                  Join thousands of users who have found their perfect playlist
                </Typography>
                <Button
                  variant="contained"
                  color="secondary"
                  size="large"
                  onClick={() => navigate('/register')}
                  sx={{ 
                    py: 1.5, 
                    px: 5, 
                    fontSize: '1.1rem',
                    fontWeight: 600,
                    borderRadius: 2,
                    backgroundColor: 'white',
                    color: '#673ab7',
                    '&:hover': {
                      backgroundColor: 'rgba(255,255,255,0.9)'
                    }
                  }}
                >
                  Start Your Journey
                </Button>
              </Box>
            </Paper>
          </Fade>
        </Container>
      </Box>

      {/* Footer */}
      <Box sx={{ bgcolor: 'grey.900', color: 'grey.300', py: 4, mt: 6 }}>
        <Container>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap' }}>
            <Typography variant="body2">
              © {new Date().getFullYear()} Emotional detection chatbot. All rights reserved.
            </Typography>
            <Box>
              <Button color="inherit" size="small">Privacy</Button>
              <Button color="inherit" size="small">Terms</Button>
              <Button color="inherit" size="small">Contact</Button>
            </Box>
          </Box>
        </Container>
      </Box>
    </Box>
  );
};

export default Landing; 