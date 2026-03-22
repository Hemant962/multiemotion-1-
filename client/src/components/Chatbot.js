import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Container,
  Paper,
  TextField,
  Button,
  Box,
  Typography,
  IconButton,
  CircularProgress,
  Grid,
  Card,
  CardContent,
  CardMedia,
  CardActions,
  Link,
  Alert,
  AppBar,
  Toolbar,
  Avatar,
  Chip,
  Fade,
  Zoom,
  Tooltip,
  Divider,
} from '@mui/material';
import {
  Send,
  Mic,
  Videocam,
  ExitToApp,
  PersonOutline,
  SmartToy,
  PlayArrow,
  MusicNote,
} from '@mui/icons-material';
import axios from 'axios';
import { useAuth } from '../contexts/AuthContext';
import useLocalStorage from '../hooks/useLocalStorage';

const Chatbot = () => {
  const { user, spotifyConnected, connectSpotify, logout } = useAuth();
  const [messages, setMessages] = useLocalStorage('chatbot_messages', []);
  const [userPreferences, setUserPreferences] = useLocalStorage('user_preferences', {
    theme: 'light',
    language: 'en',
    volume: 0.5
  });
  const [input, setInput] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [isVideoRecording, setIsVideoRecording] = useState(false);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);
  const videoRef = useRef(null);
  const videoStreamRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const navigate = useNavigate();
  const [typingTimeout, setTypingTimeout] = useState(null);
  const [isTyping, setIsTyping] = useState(false);

  // Add the addMessage function
  const addMessage = (sender, text, type = 'text') => {
    const newMessage = {
      text,
      sender,
      type,
      timestamp: new Date()
    };
    setMessages(prev => [...prev, newMessage]);
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    setMessages([
      {
        text: "Hello! I'm your Emotional detection chatbot. Tell me how you're feeling, and I'll recommend some songs to match your mood!",
        sender: 'bot',
        timestamp: new Date()
      }
    ]);
  }, []);

  const handleLogout = async () => {
    try {
      await logout();
      navigate('/');
    } catch (error) {
      console.error('Logout failed', error);
    }
  };

  const handleInputChange = (e) => {
    setInput(e.target.value);
  };

  const formatTime = (date) => {
    try {
      // If date is a string, try to parse it
      if (typeof date === 'string') {
        date = new Date(date);
      }
      
      // If date is not a valid Date object, use current time
      if (!(date instanceof Date) || isNaN(date)) {
        date = new Date();
      }

      return new Intl.DateTimeFormat('en-US', {
        hour: '2-digit',
        minute: '2-digit',
        hour12: true
      }).format(date);
    } catch (error) {
      console.error('Error formatting time:', error);
      return new Intl.DateTimeFormat('en-US', {
        hour: '2-digit',
        minute: '2-digit',
        hour12: true
      }).format(new Date());
    }
  };

  const processVoiceRecording = async (audioBlob) => {
    try {
      const formData = new FormData();
      formData.append('file', audioBlob);
      formData.append('type', 'voice');

      const response = await axios.post('http://localhost:5000/api/analyze-sentiment', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });

      // Process bot response
      if (response.data) {
        // Add bot's conversational response
        const botMessage = {
          text: response.data.message,
          sender: 'bot',
          emotion: response.data.emotion,
          sentiment: response.data.sentiment,
          isCasual: response.data.isCasual,
          timestamp: new Date()
        };
        setMessages(prev => [...prev, botMessage]);

        // If there are songs and it's not a casual conversation, add them separately
        if (response.data.songs && response.data.songs.length > 0 && !response.data.isCasual) {
          // Get appropriate song introduction message
          const songIntros = getSongIntroMessage(response.data.emotion, response.data.sentiment);
          const selectedIntro = songIntros[Math.floor(Math.random() * songIntros.length)];

          // Add song recommendations as a separate message
          const songMessage = {
            text: selectedIntro,
            sender: 'bot',
            songs: response.data.songs.map(song => ({
              name: song.name,
              artist: song.artist,
              album_art: song.album_art || 'https://placehold.co/300x300?text=No+Album+Art',
              external_url: song.external_url || '#',
              preview_url: song.preview_url || null
            })),
            emotion: response.data.emotion,
            sentiment: response.data.sentiment,
            timestamp: new Date()
          };
          setMessages(prev => [...prev, songMessage]);
        }
      }
    } catch (error) {
      console.error('Error processing voice recording:', error);
      setMessages(prev => [...prev, {
        text: 'I had trouble understanding your voice message. Could you try again?',
        sender: 'bot',
        timestamp: new Date()
      }]);
    }
  };

  const startVoiceRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data);
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        await processVoiceRecording(audioBlob);
      };

      mediaRecorder.start();
      setIsRecording(true);
    } catch (error) {
      console.error('Error starting voice recording:', error);
      setError('Failed to start voice recording. Please check your microphone permissions.');
    }
  };

  const stopVoiceRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  const getAlbumArt = (song) => {
    if (!song || !song.album_art) {
      return 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAwIiBoZWlnaHQ9IjMwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMzAwIiBoZWlnaHQ9IjMwMCIgZmlsbD0iI2YwZjBmMCIvPjx0ZXh0IHg9IjUwJSIgeT0iNTAlIiBmb250LWZhbWlseT0iQXJpYWwiIGZvbnQtc2l6ZT0iMTQiIGZpbGw9IiM2NjYiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGR5PSIuM2VtIj5ObyBJbWFnZTwvdGV4dD48L3N2Zz4=';
    }

    // Check if the URL is a valid Spotify image URL
    if (song.album_art.includes('spotify') || song.album_art.includes('scdn.co')) {
      // Return a music-themed SVG placeholder
      return 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAwIiBoZWlnaHQ9IjMwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMzAwIiBoZWlnaHQ9IjMwMCIgZmlsbD0iIzFkYjQ1ZSIvPjxwYXRoIGQ9Ik0xNTAgNzVjLTQxLjQgMC03NSA0MS40LTc1IDc1czQxLjQgNzUgNzUgNzUgNzUtNDEuNCA3NS03NS00MS40LTc1LTc1LTc1em0tMzAgMTIwdi0xMDBsNzUgNTAtNzUgNTB6IiBmaWxsPSIjZmZmIi8+PHRleHQgeD0iNTAlIiB5PSI1MCUiIGZvbnQtZmFtaWx5PSJBcmlhbCIgZm9udC1zaXplPSIxNCIgZmlsbD0iI2ZmZiIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9IjEuM2VtIj5TcG90aWZ5PC90ZXh0Pjwvc3ZnPg==';
    }

    // For other URLs, try to load them
    return song.album_art;
  };

  const handleImageError = (e) => {
    // Use a music-themed SVG placeholder for errors
    e.target.src = 'https://placehold.co/300x300?text=Image+Error';
  };

  // Helper function to handle emotional responses
  const handleEmotionalResponse = (data) => {
    // Add the user's message
    setMessages(prev => [...prev, {
      type: 'user',
      content: data.text,
      source: data.sourceType,
      timestamp: new Date()
    }]);

    // Add the emotional response
    setMessages(prev => [...prev, {
      type: 'bot',
      content: data.message,
      source: data.sourceType,
      timestamp: new Date()
    }]);

    // If there are songs, add them with emotional context
    if (data.songs && data.songs.length > 0) {
      setMessages(prev => [...prev, {
        type: 'bot',
        content: 'I thought these songs might help express how you\'re feeling:',
        source: data.sourceType,
        timestamp: new Date()
      }]);

      data.songs.forEach(song => {
        setMessages(prev => [...prev, {
          type: 'song',
          content: song,
          source: data.sourceType,
          timestamp: new Date()
        }]);
      });
    }
  };

  // Add this helper function to get emotional responses
  const getEmotionalResponse = (emotion) => {
    switch(emotion) {
      case 'happy':
        return "🌟 Your happiness is contagious! Let's keep that positive energy going with these upbeat tunes! 🎵";
      case 'sad':
        return "🫂 I hear you, and I'm here for you. Let me share some comforting melodies that might help... 🎵";
      case 'angry':
        return "💪 I can feel your frustration! Here are some powerful tracks to help you channel that energy... 🎸";
      case 'fearful':
        return "🍃 Take a deep breath with me. These calming melodies might help ease your mind... 💫";
      case 'disgusted':
        return "💫 I notice you're feeling disgusted. Let's find a way to move past this with some uplifting music... 🎵";
      case 'surprised':
        return "😮 You look surprised! Let's explore some dynamic tracks that match your excitement! 🎵";
      default:
        return "✨ Let's explore some music together! I've picked some interesting tracks that might spark something in you... 🎵";
    }
  };
function refineEmotion(input, emotion) {
  const stressKeywords = [
    'pressure', 'stress', 'tired', 'not feeling well',
    'workload', 'exhausted', 'burnout'
  ];

  const hasStress = stressKeywords.some(word =>
    input.toLowerCase().includes(word)
  );

  if (emotion === 'normal' && hasStress) {
    return 'sad';
  }

  return emotion;
}
function refineEmotion(input, emotion) {
  const stressKeywords = [
    'pressure',
    'stress',
    'tired',
    'not feeling well',
    'workload',
    'exhausted',
    'burnout'
  ];

  const lowerInput = input.toLowerCase();

  const hasStress = stressKeywords.some(word =>
    lowerInput.includes(word)
  );

  // Convert weak neutral to sad when stress exists
  if (emotion === 'normal' && hasStress) {
    return 'sad';
  }

  return emotion;
}

const handleSend = async (e) => {
  e.preventDefault();
  if (!input.trim()) return;

  // ❌ BLOCK NON-MEANINGFUL INPUT
  if (isInvalidInput(input)) {
    setMessages(prev => [
      ...prev,
      {
        text: input,
        sender: 'user',
        timestamp: new Date().toISOString()
      },
      {
        text: "❌ Not a proper input. Please enter a meaningful sentence.",
        sender: 'bot',
        timestamp: new Date().toISOString(),
        emotion: 'invalid'
      }
    ]);
    setInput('');
    return;
  }

  // 🟢 ADD USER MESSAGE
  const userMessage = {
    text: input,
    sender: 'user',
    timestamp: new Date().toISOString()
  };

  setMessages(prev => [...prev, userMessage]);
  setInput('');

  try {
    const response = await fetch(
      'http://localhost:5000/api/analyze-sentiment',
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: input }),
      }
    );

    if (!response.ok) {
      throw new Error(`Server responded with status: ${response.status}`);
    }

    const data = await response.json();

    // 🔥 REFINE EMOTION ONCE
    const detectedEmotion = refineEmotion(
      input,
      data.emotion || 'normal'
    );

    if (data.isCasual) {
      setMessages(prev => [...prev, {
        text: data.message,
        sender: 'bot',
        timestamp: new Date().toISOString(),
        emotion: detectedEmotion
      }]);
    } else {
      setMessages(prev => [...prev, {
        text: getEmotionalResponse(detectedEmotion),
        sender: 'bot',
        timestamp: new Date().toISOString(),
        songs: data.songs,
        emotion: detectedEmotion
      }]);
    }

  } catch (error) {
    console.error('Error sending message:', error);
    setMessages(prev => [...prev, {
      text: "I'm having trouble processing your message. Please try again.",
      sender: 'bot',
      timestamp: new Date().toISOString(),
      emotion: 'normal'
    }]);
  }
};



  // Helper function to get appropriate song introduction messages
  const getSongIntroMessage = (emotion, sentiment) => {
    if (emotion) {
      switch(emotion) {
        case 'happy':
          return [
            "🌟 These uplifting tunes will keep your wonderful mood soaring!",
            "✨ Let's celebrate your happiness with these joyful tracks!",
            "🎉 Your positive energy inspired these cheerful songs!",
            "💫 Keep that beautiful smile with these happy melodies!"
          ];
        case 'sad':
          return [
            "🫂 I've chosen these gentle melodies to comfort you...",
            "💜 These songs understand what you're going through...",
            "🌧️ Let these soothing tracks be your companion...",
            "✨ Music has a way of healing, here are some songs for you..."
          ];
        case 'angry':
          return [
            "💪 Channel your energy with these powerful tracks...",
            "⚡ These songs will help you express those strong feelings...",
            "🔥 Let these intense beats match your mood...",
            "💥 Turn up the volume and let it all out with these songs..."
          ];
        case 'excited':
          return [
            "🎊 Keep that amazing energy going with these upbeat tracks!",
            "⭐ Your enthusiasm will soar with these energetic songs!",
            "✨ Let's amplify your excitement with these dynamic tunes!",
            "🌟 These high-energy tracks will match your fantastic mood!"
          ];
        case 'anxious':
          return [
            "🍃 Find some peace with these calming melodies...",
            "🌊 Let these gentle songs help you feel grounded...",
            "🌸 These soothing tracks might help ease your mind...",
            "💫 Take a deep breath and let these songs wrap around you..."
          ];
        default:
          return [
            "🎵 I've picked these songs especially for your mood...",
            "✨ These tracks might resonate with how you're feeling...",
            "🎶 Here's a musical selection that matches your emotions...",
            "💫 Let these songs accompany your current state of mind..."
          ];
      }
    }

    // Use sentiment if no specific emotion is detected
    if (sentiment > 0.3) {
      return [
        "🌟 Your positive energy calls for these uplifting tracks!",
        "✨ Keep those good vibes flowing with these happy tunes!",
        "🎉 These cheerful songs will amplify your great mood!",
        "💫 Let's celebrate your positivity with these bright melodies!"
      ];
    } else if (sentiment < -0.3) {
      return [
        "💜 I've carefully chosen these songs to lift your spirits...",
        "🫂 Let these melodies provide some comfort...",
        "✨ These songs might help express what you're feeling...",
        "🌅 Music can be healing, here are some songs for you..."
      ];
    }

    return [
      "✨ Here are some songs that might resonate with you...",
      "🎵 I've selected these tracks just for this moment...",
      "🎶 Let's explore these songs together...",
      "💫 These melodies might match your current mood..."
    ];
  };
  
  // 🔴 ADD THIS FUNCTION
const isInvalidInput = (text) => {
  const cleaned = text.trim().toLowerCase();
  const words = cleaned.split(/\s+/);

  // Rule 1: Too short or single random word
  if (words.length < 2) return true;

  // Rule 2: Very long meaningless words
  if (words.some(w => w.length > 15)) return true;

  // Rule 3: Low vowel ratio (gibberish detection)
  const vowels = cleaned.match(/[aeiou]/gi) || [];
  if (vowels.length / cleaned.length < 0.25) return true;

  // Rule 4: Repeated random characters
  if (/([a-z])\1{3,}/i.test(cleaned)) return true;

  // Rule 5: Mostly non-alphabetic
  const alphaCount = cleaned.replace(/[^a-z]/g, '').length;
  if (alphaCount / cleaned.length < 0.6) return true;

  return false;
};


  const startVideoRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: true,
        audio: false // We only need video for emotion detection
      });
      
      // Store the stream reference
      videoStreamRef.current = stream;
      
      // Make sure video element exists
      if (!videoRef.current) {
        throw new Error('Video element not initialized');
      }

      // Set the stream to video element
      videoRef.current.srcObject = stream;
      await videoRef.current.play(); // Wait for video to start playing
      setIsVideoRecording(true);
    } catch (error) {
      console.error('Error starting video recording:', error);
      setError('Failed to start video recording. Please check your camera permissions.');
      // Clean up if there was an error
      if (videoStreamRef.current) {
        videoStreamRef.current.getTracks().forEach(track => track.stop());
        videoStreamRef.current = null;
      }
      setIsVideoRecording(false);
    }
  };

  const stopVideoRecording = async () => {
    try {
      if (!videoRef.current || !videoStreamRef.current) {
        throw new Error('Video recording not properly initialized');
      }

      // Capture the current frame
      const canvas = document.createElement('canvas');
      canvas.width = videoRef.current.videoWidth;
      canvas.height = videoRef.current.videoHeight;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(videoRef.current, 0, 0);

      // Convert to blob
      const imageBlob = await new Promise(resolve => {
        canvas.toBlob(resolve, 'image/jpeg', 0.8);
      });

      // Stop all tracks and clean up
      videoStreamRef.current.getTracks().forEach(track => track.stop());
      videoRef.current.srcObject = null;
      videoStreamRef.current = null;
      setIsVideoRecording(false);

      // Process the frame
      await processVideoFrame(imageBlob);
    } catch (error) {
      console.error('Error stopping video recording:', error);
      setError('Failed to process video. Please try again.');
      // Clean up on error
      if (videoStreamRef.current) {
        videoStreamRef.current.getTracks().forEach(track => track.stop());
        videoStreamRef.current = null;
      }
      if (videoRef.current) {
        videoRef.current.srcObject = null;
      }
      setIsVideoRecording(false);
    }
  };
  
  

  // Update the processVideoFrame function
  const processVideoFrame = async (blob) => {
    try {
      const formData = new FormData();
      const file = new File([blob], 'video-frame.jpg', { type: 'image/jpeg' });
      formData.append('file', file);
      formData.append('type', 'video');

      const response = await fetch('http://localhost:5000/api/analyze-sentiment', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Server responded with status: ${response.status}`);
      }

      const data = await response.json();

      // Add user message
      setMessages(prev => [...prev, {
        text: "Analyzing your expression...",
        sender: 'user',
        timestamp: new Date().toISOString(),
        emotion: 'normal'
      }]);

      // Add bot message with emotion-based response
      setMessages(prev => [...prev, {
        text: getEmotionalResponse(data.emotion),
        sender: 'bot',
        timestamp: new Date().toISOString(),
        songs: data.songs,
        emotion: data.emotion || 'normal'
      }]);
    } catch (error) {
      console.error('Error processing video frame:', error);
      setMessages(prev => [...prev, {
        text: "I'm having trouble analyzing your expression. Please try again.",
        sender: 'bot',
        timestamp: new Date().toISOString(),
        emotion: 'normal'
      }]);
    }
  };

  const handleResponse = (response) => {
    if (!response) {
      setError('No response received from server');
      return;
    }

    // Add user message first
    const userMessage = {
      text: response.text,
      sender: 'user',
      timestamp: new Date()
    };
    setMessages(prev => [...prev, userMessage]);

    // Add emotional or casual response
    const botMessage = {
      text: response.message,
      sender: 'bot',
      emotion: response.emotion,
      sentiment: response.sentiment,
      isCasual: response.isCasual,
      timestamp: new Date()
    };
    setMessages(prev => [...prev, botMessage]);

    // If there are songs and it's not a casual conversation, add them with context
    if (response.songs && response.songs.length > 0 && !response.isCasual) {
      let songIntroMessage = "";
      
      // Determine song introduction based on emotion/sentiment
      if (response.emotion) {
        switch(response.emotion) {
          case 'happy':
            songIntroMessage = "🌟 Your happiness is contagious! Let's keep that positive energy going with these upbeat tunes! 🎵";
            break;
          case 'sad':
            songIntroMessage = "🫂 I hear you, and I'm here for you. Let me share some comforting melodies that might help... 🎵";
            break;
          case 'angry':
            songIntroMessage = "💪 I can feel your frustration! Here are some powerful tracks to help you channel that energy... 🎸";
            break;
          case 'fearful':
            songIntroMessage = "🍃 Take a deep breath with me. These calming melodies might help ease your mind... 💫";
            break;
          case 'disgusted':
            songIntroMessage = "💫 I notice you're feeling disgusted. Let's find a way to move past this with some uplifting music... 🎵";
            break;
          case 'surprised':
            songIntroMessage = "😮 You look surprised! Let's explore some dynamic tracks that match your excitement! 🎵";
            break;
          default:
            songIntroMessage = "✨ Let's explore some music together! I've picked some interesting tracks that might spark something in you... 🎵";
        }
      } else if (response.sentiment) {
        // Use sentiment if no specific emotion is detected
        if (response.sentiment > 0.3) {
          songIntroMessage = "🌟 Your positive energy calls for these uplifting tracks! Let's keep the good vibes going! 🎵";
        } else if (response.sentiment < -0.3) {
          songIntroMessage = "💜 I've carefully chosen these songs to lift your spirits... Let the music heal your heart... 🎵";
        } else {
          songIntroMessage = "✨ Here are some songs that might resonate with your current mood... 🎵";
        }
      }

      const songMessage = {
        text: songIntroMessage,
        sender: 'bot',
        songs: response.songs.map(song => ({
          name: song.name,
          artist: song.artist,
          album_art: song.album_art || 'https://placehold.co/300x300?text=No+Album+Art',
          external_url: song.external_url || '#',
          preview_url: song.preview_url || null
        })),
        emotion: response.emotion,
        sentiment: response.sentiment,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, songMessage]);
    }
  };

  // Helper function to check if a string is a valid URL
  const isValidUrl = (url) => {
    try {
      return Boolean(new URL(url));
    } catch (e) {
      return false;
    }
  };

  // Helper function to safely get external URL
  const getExternalUrl = (song) => {
    return song.external_url || '#';
  };

  // Helper function to safely get preview URL
  const getPreviewUrl = (song) => {
    return song.preview_url || null;
  };

  const getSentimentColor = (sentiment) => {
    switch(sentiment) {
      case 'positive':
        return '#4caf50';
      case 'negative':
        return '#f44336';
      default:
        return '#2196f3';
    }
  };

  const MessageBubble = ({ message, sender }) => {
    const isBot = sender === 'bot';
    const hasEmoji = /[\u{1F300}-\u{1F9FF}]/u.test(message.text || '');
    
    // Helper function to get message content
    const getMessageContent = () => {
      if (typeof message.text === 'string') return message.text;
      if (typeof message.content === 'string') return message.content;
      if (typeof message === 'string') return message;
      return ''; // Default empty string if no valid content
    };

    // Get emotion emoji
    const getEmotionEmoji = (emotion) => {
      switch(emotion) {
        case 'happy':
          return '😊';
        case 'sad':
          return '😢';
        case 'angry':
          return '😠';
        case 'fearful':
          return '😨';
        case 'disgusted':
          return '🤢';
        case 'surprised':
          return '😮';
		case 'invalid':
			return '❌';
		case 'normal':
			return '😐';
        default:
          return '';
      }
    };
    
    return (
      <Box
        sx={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: sender === 'user' ? 'flex-end' : 'flex-start',
          mb: 2,
          maxWidth: '80%',
          alignSelf: sender === 'user' ? 'flex-end' : 'flex-start',
        }}
      >
        <Box
          sx={{
            display: 'flex',
            alignItems: 'flex-start',
            flexDirection: sender === 'user' ? 'row-reverse' : 'row',
            gap: 1,
          }}
        >
          <Avatar
            sx={{
              bgcolor: sender === 'user' ? 'primary.main' : 'secondary.main',
              width: 32,
              height: 32,
            }}
          >
            {sender === 'user' ? <PersonOutline /> : <SmartToy />}
          </Avatar>
          
          <Box sx={{ maxWidth: '100%' }}>
            <Card
              elevation={0}
              sx={{
                borderRadius: 3,
                bgcolor: sender === 'user' ? 'primary.main' : 'white',
                color: sender === 'user' ? 'white' : 'text.primary',
                position: 'relative',
                '&::before': {
                  content: '""',
                  position: 'absolute',
                  top: 12,
                  [sender === 'user' ? 'right' : 'left']: -8,
                  borderStyle: 'solid',
                  borderWidth: sender === 'user' ? '8px 0 8px 8px' : '8px 8px 8px 0',
                  borderColor: sender === 'user' 
                    ? `transparent transparent transparent ${theme => theme.palette.primary.main}`
                    : `transparent white transparent transparent`
                }
              }}
            >
              <CardContent
                sx={{
                  p: hasEmoji ? '8px 16px' : '12px 16px',
                  '&:last-child': { pb: hasEmoji ? '8px' : '12px' },
                  fontSize: hasEmoji ? '1.2rem' : '1rem',
                }}
              >
                <Typography
                  variant="body1"
                  sx={{
                    whiteSpace: 'pre-wrap',
                    wordBreak: 'break-word',
                    '& .emoji': { fontSize: '1.4em', verticalAlign: 'middle' }
                  }}
                >
                  {getMessageContent()}
                </Typography>
                {isBot && message.emotion && message.emotion !== 'invalid' && (
                  <Typography
                    variant="caption"
                    sx={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: 0.5,
                      mt: 1,
                      color: sender === 'user' ? 'white' : 'text.secondary'
                    }}
                  >
                    {getEmotionEmoji(message.emotion)} Detected emotion: {message.emotion}
                  </Typography>
                )}
              </CardContent>
            </Card>
            
            <Typography
              variant="caption"
              color="text.secondary"
              sx={{
                display: 'block',
                textAlign: sender === 'user' ? 'right' : 'left',
                mt: 0.5,
                mx: 1,
              }}
            >
              {formatTime(message.timestamp)}
            </Typography>
          </Box>
        </Box>
        
        {message.songs && message.songs.length > 0 && (
          <Box sx={{ mt: 1, width: '100%' }}>
            <Grid container spacing={1}>
              {message.songs.map((song, idx) => (
                <Grid item xs={12} sm={6} key={idx}>
                  <SongCard song={song} />
                </Grid>
              ))}
            </Grid>
          </Box>
        )}
      </Box>
    );
  };
  function isStressSentence(text) {
  const stressKeywords = [
    'pressure', 'stress', 'tired', 'not feeling well',
    'overwork', 'workload', 'exhausted', 'burnout'
  ];

  const lower = text.toLowerCase();
  return stressKeywords.some(word => lower.includes(word));
}

  const SongCard = ({ song }) => (
    <Card 
      variant="outlined" 
      sx={{ 
        display: 'flex',
        borderRadius: 2,
        overflow: 'hidden',
        transition: 'all 0.3s ease',
        '&:hover': {
          transform: 'translateY(-4px)',
          boxShadow: '0 6px 12px rgba(0,0,0,0.1)'
        },
        background: 'linear-gradient(145deg, #ffffff 0%, #f0f2f5 100%)'
      }}
    >
      <Box 
        sx={{ 
          width: 100, 
          height: 100, 
          position: 'relative',
          overflow: 'hidden'
        }}
      >
        <CardMedia
          component="img"
          image={getAlbumArt(song)}
          alt={song.name}
          onError={handleImageError}
          sx={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transition: 'transform 0.3s ease',
            '&:hover': {
              transform: 'scale(1.1)'
            }
          }}
        />
        <Box
          sx={{ 
            position: 'absolute',
            bottom: 0,
            left: 0,
            right: 0,
            background: 'linear-gradient(transparent, rgba(0,0,0,0.6))',
            p: 0.5,
            display: 'flex',
            justifyContent: 'center'
          }}
        >
          {song.preview_url && (
            <IconButton 
              size="small" 
              sx={{ color: 'white' }}
              href={song.preview_url}
              target="_blank"
            >
              <PlayArrow />
            </IconButton>
          )}
        </Box>
      </Box>
      
      <Box sx={{ 
        display: 'flex', 
        flexDirection: 'column', 
        flexGrow: 1, 
        p: 1.5,
        background: 'linear-gradient(145deg, #ffffff 0%, #f0f2f5 100%)'
      }}>
        <Typography 
          variant="subtitle1" 
          sx={{ 
            fontWeight: 600,
            mb: 0.5,
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap'
          }}
        >
          {song.name}
        </Typography>
        
        <Typography 
          variant="body2" 
          color="text.secondary"
          sx={{ 
            mb: 1,
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap'
          }}
        >
          {song.artist}
        </Typography>
        
        <Box sx={{ 
          mt: 'auto', 
          display: 'flex', 
          alignItems: 'center',
          justifyContent: 'space-between'
        }}>
          <Link
            href={getExternalUrl(song)}
            target="_blank"
            underline="none"
            sx={{
              display: 'flex',
              alignItems: 'center',
              color: 'primary.main',
              '&:hover': {
                color: 'primary.dark'
              }
            }}
          >
            <MusicNote sx={{ fontSize: 18, mr: 0.5 }} />
            <Typography variant="caption">Listen on Spotify</Typography>
          </Link>
        </Box>
      </Box>
    </Card>
  );

  return (
    <Fade in={true}>
      <Box sx={{ 
        display: 'flex', 
        flexDirection: 'column', 
        height: '100vh',
        background: 'linear-gradient(135deg, #f5f7fa 0%, #e4e9f2 100%)'
      }}>
        <AppBar 
          position="static" 
          elevation={0}
          sx={{
            background: 'linear-gradient(135deg, #1976d2 0%, #1565c0 100%)',
          }}
        >
          <Toolbar sx={{ justifyContent: 'space-between' }}>
            <Box sx={{ display: 'flex', alignItems: 'center' }}>
              <SmartToy sx={{ mr: 1 }} />
              <Typography variant="h6" component="div">
                Emotional Detection Chatbot
              </Typography>
            </Box>
            
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
              <Chip
                avatar={<Avatar>{user?.username?.charAt(0).toUpperCase() || 'U'}</Avatar>}
                label={user?.username || 'User'}
                variant="outlined"
                sx={{ 
                  bgcolor: 'rgba(255,255,255,0.1)',
                  color: 'white',
                  borderColor: 'rgba(255,255,255,0.3)',
                  '& .MuiChip-avatar': {
                    bgcolor: 'primary.dark',
                    color: 'white'
                  }
                }}
              />
              <Tooltip title="Logout">
                <IconButton 
                  color="inherit"
                  onClick={handleLogout}
                  sx={{
                    '&:hover': {
                      bgcolor: 'rgba(255,255,255,0.1)'
                    }
                  }}
                >
                  <ExitToApp />
                </IconButton>
              </Tooltip>
            </Box>
          </Toolbar>
        </AppBar>

        {/* Video preview - always rendered but conditionally visible */}
        <Box sx={{ 
          position: 'fixed', 
          bottom: 100, 
          right: 20, 
          width: 200, 
          height: 150, 
          bgcolor: 'background.paper',
          borderRadius: 2,
          overflow: 'hidden',
          boxShadow: 3,
          zIndex: 1000,
          display: isVideoRecording ? 'block' : 'none' // Hide instead of unmounting
        }}>
          <video
            ref={videoRef}
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
            autoPlay
            playsInline
            muted
          />
        </Box>

        <Container 
          maxWidth="md" 
          sx={{ 
            flexGrow: 1, 
            display: 'flex', 
            flexDirection: 'column', 
            py: 3,
            gap: 2
          }}
        >
          <Paper
            elevation={2}
            sx={{
              flexGrow: 1,
              display: 'flex',
              flexDirection: 'column',
              borderRadius: 4,
              overflow: 'hidden',
              bgcolor: 'background.paper',
              border: '1px solid',
              borderColor: 'divider',
            }}
          >
            <Box
              sx={{
                flexGrow: 1,
                p: 3,
                overflowY: 'auto',
                display: 'flex',
                flexDirection: 'column',
                gap: 2,
                bgcolor: '#f8fafc',
              }}
            >
              {messages.map((message, index) => (
                <Zoom
                  in={true}
                  key={index}
                  style={{ transitionDelay: `${index * 50}ms` }}
                >
                  <Box sx={{ width: '100%' }}>
                    <MessageBubble message={message} sender={message.sender} />
                  </Box>
                </Zoom>
              ))}
              
              {isTyping && (
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, pl: 1 }}>
                  <Avatar
                    sx={{
                      bgcolor: 'secondary.main',
                      width: 32,
                      height: 32,
                    }}
                  >
                    <SmartToy fontSize="small" />
                  </Avatar>
                  <Card
                    elevation={0}
                    sx={{
                      borderRadius: 3,
                      bgcolor: 'white',
                      maxWidth: 'fit-content',
                    }}
                  >
                    <CardContent sx={{ py: 1, px: 2 }}>
                      <Box sx={{ display: 'flex', gap: 0.5 }}>
                        <CircularProgress size={8} />
                        <CircularProgress size={8} sx={{ animationDelay: '0.2s' }} />
                        <CircularProgress size={8} sx={{ animationDelay: '0.4s' }} />
                    </Box>
                    </CardContent>
                  </Card>
                </Box>
              )}
              
              <div ref={messagesEndRef} />
            </Box>
            
            <Divider />
            
            <Box 
              component="form" 
              onSubmit={handleSend} 
              sx={{ 
                p: 2, 
                bgcolor: 'white',
                borderTop: '1px solid',
                borderColor: 'divider',
                display: 'flex', 
                alignItems: 'center',
                gap: 1,
              }}
            >
              <TextField
                fullWidth
                variant="outlined"
                placeholder="Type your message..."
                value={input}
                onChange={handleInputChange}
                disabled={isProcessing}
                size="small"
                sx={{
                  '& .MuiOutlinedInput-root': {
                    borderRadius: 3,
                    bgcolor: '#f8fafc',
                  }
                }}
              />

              <Tooltip title={isRecording ? "Stop Recording" : "Start Voice Recording"}>
                <span>
                <IconButton
                    color={isRecording ? "error" : "default"}
                    onClick={isRecording ? stopVoiceRecording : startVoiceRecording}
                    disabled={isProcessing || isVideoRecording}
                  sx={{ 
                      '&:hover': { bgcolor: 'action.hover' }
                    }}
                  >
                    <Mic />
                  </IconButton>
                </span>
              </Tooltip>

              <Tooltip title={isVideoRecording ? "Stop Video" : "Start Video Recording"}>
                <span>
                  <IconButton
                    color={isVideoRecording ? "error" : "default"}
                    onClick={isVideoRecording ? stopVideoRecording : startVideoRecording}
                    disabled={isProcessing || isRecording}
                      sx={{
                      '&:hover': { bgcolor: 'action.hover' }
                    }}
                  >
                    <Videocam />
                </IconButton>
                </span>
              </Tooltip>

              <Tooltip title={isProcessing ? "Processing..." : "Send message"}>
                <span>
              <Button
                type="submit"
                variant="contained"
                    disabled={isProcessing || (!input.trim() && !isRecording && !isVideoRecording)}
                sx={{ 
                  borderRadius: 3,
                  px: 3,
                      minWidth: 100,
                      bgcolor: 'primary.main',
                  '&:hover': {
                        bgcolor: 'primary.dark',
                      },
                      '&.Mui-disabled': {
                        bgcolor: 'action.disabledBackground',
                      }
                    }}
                  >
                    {isProcessing ? (
                      <CircularProgress size={24} color="inherit" />
                    ) : (
                      <>
                        Send
                        <Send sx={{ ml: 1, fontSize: 18 }} />
                      </>
                    )}
                  </Button>
                </span>
              </Tooltip>
            </Box>
          </Paper>
        </Container>
      </Box>
    </Fade>
  );
};

export default Chatbot; 