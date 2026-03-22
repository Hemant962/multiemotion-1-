import React, { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [spotifyConnected, setSpotifyConnected] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem('token');
    const spotifyToken = localStorage.getItem('spotify_token');
    
    if (token) {
      setUser({ token });
    }
    
    if (spotifyToken) {
      setSpotifyConnected(true);
    }
    
    setLoading(false);
  }, []);

  const login = async (username, password) => {
    try {
      const response = await axios.post('http://localhost:5000/api/login', {
        username,
        password,
      });
      
      const { token } = response.data;
      localStorage.setItem('token', token);
      setUser({ token, username });
      return { success: true, message: 'Login successful!' };
    } catch (error) {
      console.error('Login error:', error);
      const errorMessage = error.response?.data?.message || 'Login failed';
      return { 
        success: false, 
        message: errorMessage
      };
    }
  };

  const register = async (username, password) => {
    try {
      const response = await axios.post('http://localhost:5000/api/register', {
        username,
        password
      });

      if (response.status === 201) {
        // Registration successful, automatically log in
        const loginResult = await login(username, password);
        
        if (loginResult.success) {
          return { 
            success: true, 
            message: 'Registration successful!',
            username: response.data.username
          };
        } else {
          return {
            success: false,
            message: 'Registration successful but login failed',
            details: 'Please try logging in manually'
          };
        }
      }
    } catch (error) {
      console.error('Registration error:', error);
      const errorMessage = error.response?.data?.message || 'Registration failed';
      const errorDetails = error.response?.data?.details || 'Please try again';
      return { 
        success: false, 
        message: errorMessage,
        details: errorDetails
      };
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('spotify_token');
    setUser(null);
    setSpotifyConnected(false);
  };

  const connectSpotify = () => {
    if (!user) {
      return;
    }
    const state = user.username; // Use username as state
    const scopes = ['user-read-private', 'user-read-email', 'user-top-read', 'playlist-read-private'];
    const clientId = process.env.REACT_APP_SPOTIFY_CLIENT_ID;
    const redirectUri = `${process.env.REACT_APP_API_URL}/api/spotify/callback`;
    
    const authUrl = `https://accounts.spotify.com/authorize?${new URLSearchParams({
      response_type: 'code',
      client_id: clientId,
      scope: scopes.join(' '),
      redirect_uri: redirectUri,
      state: state
    }).toString()}`;

    window.location.href = authUrl;
  };

  if (loading) {
    return <div>Loading...</div>;
  }

  return (
    <AuthContext.Provider value={{ 
      user, 
      login, 
      register, 
      logout, 
      spotifyConnected, 
      connectSpotify 
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}; 