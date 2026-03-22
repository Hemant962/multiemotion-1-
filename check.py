const express = require('express');
const cors = require('cors');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const natural = require('natural');
const socketIo = require('socket.io');
const SpotifyWebApi = require('spotify-web-api-node');
const querystring = require('querystring');
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const { spawn } = require('child_process');
const faceapi = require('face-api.js');
const canvas = require('canvas');
const { Canvas, Image } = canvas;
faceapi.env.monkeyPatch({ Canvas, Image });
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 5000;

// Sentiment word lists
const positiveSentimentWords = [
  'happy', 'joy', 'excited', 'great', 'wonderful', 'amazing', 'fantastic', 'awesome',
  'love', 'loved', 'like', 'liked', 'delight', 'delighted', 'pleasure', 'pleased',
  'glad', 'joyful', 'merry', 'cheerful', 'jolly', 'jovial', 'gleeful', 'grateful',
  'thankful', 'content', 'contented', 'satisfied', 'thrilled', 'elated', 'ecstatic',
  'overjoyed', 'blissful', 'blessed', 'fortunate', 'lucky', 'favorite', 'favourite',
  'best', 'better', 'superb', 'excellent', 'perfect', 'ideal', 'outstanding',
  'terrific', 'brilliant', 'splendid', 'marvelous', 'incredible', 'unbelievable',
  'fabulous', 'phenomenal', 'sensational', 'extraordinary', 'exceptional',
  'superior', 'supreme', 'first-rate', 'first-class', 'top-notch', 'tip-top',
  'A1', 'ace', 'crack', 'crackerjack', 'dandy', 'divine', 'dreamy', 'heavenly',
  'peachy', 'prime', 'prize', 'quality', 'select', 'sterling', 'super', 'superior',
  'wonderful', 'admirable', 'commendable', 'deserving', 'estimable', 'exemplary',
  'laudable', 'meritorious', 'praiseworthy', 'respectable', 'worthy', 'appreciated',
  'cherished', 'esteemed', 'honored', 'precious', 'prized', 'treasured', 'valued',
  'welcome', 'wanted', 'desired', 'enjoyed', 'liked', 'loved', 'preferred',
  'sought-after', 'wished-for', 'yearned-for', 'longed-for', 'craved', 'coveted',
  'admired', 'adored', 'applauded', 'approved', 'commended', 'complimented',
  'congratulated', 'endorsed', 'extolled', 'favored', 'praised', 'recommended',
  'supported', 'acclaimed', 'celebrated', 'cheered', 'clapped', 'congratulated',
  'hailed', 'honored', 'lauded', 'saluted', 'touted', 'welcomed', 'applauded',
  'cheered', 'encouraged', 'inspired', 'motivated', 'uplifted', 'boosted',
  'buoyed', 'elevated', 'enhanced', 'enriched', 'improved', 'upgraded',
  'advanced', 'developed', 'evolved', 'grown', 'matured', 'progressed',
  'thrived', 'flourished', 'prospered', 'succeeded', 'triumphed', 'won',
  'achieved', 'accomplished', 'attained', 'earned', 'gained', 'obtained',
  'reached', 'realized', 'secured', 'acquired', 'collected', 'gathered',
  'harvested', 'reaped', 'received', 'retrieved', 'secured', 'won','good',
  'great', 'fantastic', 'wonderful', 'amazing', 'fantastic', 'awesome', 'fantastic',
  'excellent', 'fabulous', 'phenomenal', 'sensational', 'extraordinary', 'exceptional',
  'superior', 'supreme', 'first-rate', 'first-class', 'top-notch', 'tip-top',
  'A1', 'ace', 'crack', 'crackerjack', 'dandy', 'divine', 'dreamy', 'heavenly',
  'peachy', 'prime', 'prize', 'quality', 'select', 'sterling', 'super', 'superior',
  'wonderful', 'admirable', 'commendable', 'deserving', 'estimable', 'exemplary',
  'laudable', 'meritorious', 'praiseworthy', 'respectable', 'worthy', 'appreciated',
];

const negativeSentimentWords = [
  'sad', 'unhappy', 'depressed', 'miserable', 'gloomy', 'down', 'low', 'blue',
  'disappointed', 'disheartened', 'discouraged', 'dispirited', 'downcast',
  'downhearted', 'crestfallen', 'dejected', 'despondent', 'forlorn', 'gloomy',
  'glum', 'melancholy', 'morose', 'sorrowful', 'woeful', 'wretched', 'dismal',
  'dreary', 'bleak', 'dark', 'grim', 'somber', 'sombre', 'black', 'funereal',
  'mournful', 'plaintive', 'tragic', 'troubled', 'worried', 'anxious', 'nervous',
  'tense', 'stressed', 'strained', 'overwrought', 'frazzled', 'fretful', 'jittery',
  'jumpy', 'restless', 'uneasy', 'upset', 'disturbed', 'perturbed', 'agitated',
  'bothered', 'disquieted', 'distressed', 'flustered', 'ruffled', 'troubled',
  'unsettled', 'worried', 'afraid', 'fearful', 'frightened', 'scared', 'terrified',
  'horrified', 'alarmed', 'panicked', 'startled', 'shocked', 'stunned', 'dismayed',
  'appalled', 'aghast', 'horrified', 'horror-struck', 'horror-stricken', 'petrified',
  'terrified', 'terror-stricken', 'terror-struck', 'frightened', 'scared', 'spooked',
  'startled', 'unnerved', 'unsettled', 'worried', 'anxious', 'concerned', 'nervous',
  'tense', 'uneasy', 'upset', 'disturbed', 'perturbed', 'agitated', 'bothered',
  'disquieted', 'distressed', 'flustered', 'ruffled', 'troubled', 'unsettled',
  'worried', 'afraid', 'fearful', 'frightened', 'scared', 'terrified', 'horrified',
  'alarmed', 'panicked', 'startled', 'shocked', 'stunned', 'dismayed', 'appalled',
  'aghast', 'horrified', 'horror-struck', 'horror-stricken', 'petrified',
  'terrified', 'terror-stricken', 'terror-struck', 'frightened', 'scared', 'spooked',
  'startled', 'unnerved', 'unsettled', 'worried', 'anxious', 'concerned', 'nervous',
  'tense', 'uneasy', 'upset', 'disturbed', 'perturbed', 'agitated', 'bothered',
  'disquieted', 'distressed', 'flustered', 'ruffled', 'troubled', 'unsettled','bad',
  'terrible', 'awful', 'horrible', 'horrendous', 'dreadful', 'disastrous', 'catastrophic',
  'disappointing', 'disheartening', 'discouraging', 'dispirited', 'downcast',
  'downhearted', 'crestfallen', 'dejected', 'despondent', 'forlorn', 'gloomy',
  'glum', 'melancholy', 'morose', 'sorrowful', 'woeful', 'wretched', 'dismal',
  'dreary', 'bleak', 'dark', 'grim', 'somber', 'sombre', 'black', 'funereal',
  'mournful', 'plaintive', 'tragic', 'troubled', 'worried', 'anxious', 'nervous',
  
];

// Default fallback songs for different moods
const fallbackSongs = {
  positive: [
    {
      name: "Happy",
      artist: "Pharrell Williams",
      external_url: "https://open.spotify.com/track/60nZcImufyMA1MKQY3dcCO",
      album_art: "https://i.scdn.co/image/ab67616d0000b273cb4ec52c48a6b071ed2ab6bc",
      popularity: 84,
      duration_ms: 232720,
      preview_url: "https://p.scdn.co/mp3-preview/c3c37b37c711da856a0917d7d4723733c97d5a7a",
      album_name: "G I R L",
      release_date: "2014-03-03",
      duration_formatted: "3:52",
      genres: ["pop"],
      explicit: false,
      popularity_percentage: 84
    },
    {
      name: "Don't Stop Believin'",
      artist: "Journey",
      external_url: "https://open.spotify.com/track/4bHsxqR3GMrXTxEPLuK5ue",
      album_art: "https://i.scdn.co/image/ab67616d0000b273c5653f9038e42b443b24bb77",
      popularity: 82,
      duration_ms: 250626,
      preview_url: "https://p.scdn.co/mp3-preview/4f9e45f9780fcdf839238fc6c5d7b8d70bbba517",
      album_name: "Escape",
      release_date: "1981-07-17",
      duration_formatted: "4:10",
      genres: ["rock"],
      explicit: false,
      popularity_percentage: 82
    },
    {
      name: "Walking on Sunshine",
      artist: "Katrina & The Waves",
      external_url: "https://open.spotify.com/track/05wIrZSwuaVWhcv5FfqeH0",
      album_art: "https://i.scdn.co/image/ab67616d0000b273c523c7c1d9d89c4d200c7890",
      popularity: 80,
      duration_ms: 238000,
      preview_url: "https://p.scdn.co/mp3-preview/8b3f1a1d9b11c7f2ae3b4a0f88579b6f9c4c2338",
      album_name: "Walking on Sunshine",
      release_date: "1983",
      duration_formatted: "3:58",
      genres: ["pop", "rock"],
      explicit: false,
      popularity_percentage: 80
    }
  ],
  negative: [
    {
      name: "Someone Like You",
      artist: "Adele",
      external_url: "https://open.spotify.com/track/3bNv3VuUOKgrf5hu3YcuRo",
      album_art: "https://i.scdn.co/image/ab67616d0000b273295d0fb379a3a0f2094dd8a9",
      popularity: 83,
      duration_ms: 285080,
      preview_url: "https://p.scdn.co/mp3-preview/62a86788ae1001d2fa1bbcee188343502a9f3ce7",
      album_name: "21",
      release_date: "2011-01-19",
      duration_formatted: "4:45",
      genres: ["pop"],
      explicit: false,
      popularity_percentage: 83
    },
    {
      name: "Fix You",
      artist: "Coldplay",
      external_url: "https://open.spotify.com/track/7LVHVU3tWfcxj5aiPFEW4Q",
      album_art: "https://i.scdn.co/image/ab67616d0000b273de09e02aa7febf30b7c02d82",
      popularity: 85,
      duration_ms: 296573,
      preview_url: "https://p.scdn.co/mp3-preview/29dee7e588b4845425b3811761967a4f43eef093",
      album_name: "X&Y",
      release_date: "2005-06-06",
      duration_formatted: "4:56",
      genres: ["alternative rock"],
      explicit: false,
      popularity_percentage: 85
    },
    {
      name: "All By Myself",
      artist: "Celine Dion",
      external_url: "https://open.spotify.com/track/2oG3BgqhvqXVLFfYYXgdf4",
      album_art: "https://i.scdn.co/image/ab67616d0000b273c5805a9a3c3c7bf3e8107505",
      popularity: 75,
      duration_ms: 311000,
      preview_url: "https://p.scdn.co/mp3-preview/8b3f1a1d9b11c7f2ae3b4a0f88579b6f9c4c2338",
      album_name: "Falling into You",
      release_date: "1996",
      duration_formatted: "5:11",
      genres: ["pop"],
      explicit: false,
      popularity_percentage: 75
    }
  ],
  neutral: [
    {
      name: "Africa",
      artist: "Toto",
      external_url: "https://open.spotify.com/track/2374M0fQpWi3dLnB54qaLX",
      album_art: "https://i.scdn.co/image/ab67616d0000b273c0f70b4e02e4a16a67e6390f",
      popularity: 87,
      duration_ms: 295893,
      preview_url: "https://p.scdn.co/mp3-preview/9a5e4f2aa98388b17f63dd6d34e14beca2a3c7cf",
      album_name: "Toto IV",
      release_date: "1982-04-08",
      duration_formatted: "4:55",
      genres: ["rock"],
      explicit: false,
      popularity_percentage: 87
    },
    {
      name: "Clocks",
      artist: "Coldplay",
      external_url: "https://open.spotify.com/track/0BCPKOYdS2jbQ8iyB56Zns",
      album_art: "https://i.scdn.co/image/ab67616d0000b27390afd8e4ec6d787114ed3c60",
      popularity: 82,
      duration_ms: 307879,
      preview_url: "https://p.scdn.co/mp3-preview/a848d1fc7966826e761b23f5fefa5cc27be131fa",
      album_name: "A Rush of Blood to the Head",
      release_date: "2002-08-12",
      duration_formatted: "5:07",
      genres: ["alternative rock"],
      explicit: false,
      popularity_percentage: 82
    },
    {
      name: "Imagine",
      artist: "John Lennon",
      external_url: "https://open.spotify.com/track/7pKfPomDEeI4TPT6EOYjn9",
      album_art: "https://i.scdn.co/image/ab67616d0000b273872d05a75aa2614c72c6ef7e",
      popularity: 82,
      duration_ms: 183000,
      preview_url: "https://p.scdn.co/mp3-preview/8b3f1a1d9b11c7f2ae3b4a0f88579b6f9c4c2338",
      album_name: "Imagine",
      release_date: "1971",
      duration_formatted: "3:03",
      genres: ["rock", "classic rock"],
      explicit: false,
      popularity_percentage: 82
    }
  ]
};

// Create uploads directory if it doesn't exist
const uploadsDir = path.join(__dirname, 'uploads');
if (!fs.existsSync(uploadsDir)) {
  fs.mkdirSync(uploadsDir);
}

// Middleware
app.use(cors({
  origin: 'http://localhost:3000',
  methods: ['GET', 'POST', 'PUT', 'DELETE'],
  credentials: true
}));
app.use(express.json());

// Configure multer for file uploads
const storage = multer.diskStorage({
  destination: function (req, file, cb) {
    cb(null, 'uploads/');
  },
  filename: function (req, file, cb) {
    cb(null, Date.now() + '-' + file.originalname);
  }
});

const fileFilter = (req, file, cb) => {
  if (file.mimetype.startsWith('audio/') || 
      file.mimetype.startsWith('video/') || 
      file.mimetype.startsWith('image/')) {
    cb(null, true);
  } else {
    cb(new Error('Only audio, video, and image files are allowed!'), false);
  }
};

const upload = multer({ 
  storage: storage,
  fileFilter: fileFilter,
  limits: {
    fileSize: 10 * 1024 * 1024 // 10MB limit
  }
});

// Spotify API setup
const spotifyApi = new SpotifyWebApi({
  clientId: process.env.SPOTIFY_CLIENT_ID,
  clientSecret: process.env.SPOTIFY_CLIENT_SECRET,
  redirectUri: process.env.SPOTIFY_REDIRECT_URI
});

// In-memory storage (replace with database in production)
const users = [];
const JWT_SECRET = process.env.JWT_SECRET || 'your-secret-key';

// Load users from file
const loadUsers = () => {
  try {
    const data = fs.readFileSync(path.join(__dirname, 'users.json'), 'utf8');
    return JSON.parse(data);
  } catch (error) {
    console.log('No existing users file, starting fresh');
    return [];
  }
};

// Save users to file
const saveUsers = () => {
  fs.writeFileSync(path.join(__dirname, 'users.json'), JSON.stringify(users, null, 2));
};

// Initialize users from file
users.push(...loadUsers());

// Authentication middleware
const authenticateToken = (req, res, next) => {
  console.log('Authentication middleware called');
  console.log('Headers:', req.headers);
  
  const authHeader = req.headers['authorization'];
  console.log('Auth header:', authHeader);
  
  if (!authHeader) {
    console.log('No authorization header found');
    return res.status(401).json({ 
      message: 'Authentication required',
      details: 'Please log in to continue'
    });
  }

  const token = authHeader.split(' ')[1];
  console.log('Extracted token:', token ? 'Present' : 'Missing');
  
  if (!token) {
    console.log('No token found in authorization header');
    return res.status(401).json({ 
      message: 'Authentication required',
      details: 'Please log in to continue'
    });
  }

  jwt.verify(token, JWT_SECRET, (err, user) => {
    if (err) {
      console.log('Token verification failed:', err.message);
      return res.status(403).json({ 
        message: 'Invalid token',
        details: 'Please log in again'
      });
    }
    console.log('Token verified successfully for user:', user);
    req.user = user;
    next();
  });
};

// Routes
app.post('/api/register', async (req, res) => {
  try {
    console.log('Registration request received:', req.body);
    const { username, email, password } = req.body;
    
    // Validate input
    if (!username || !password) {
      return res.status(400).json({ 
        message: 'Username and password are required',
        details: {
          username: !username ? 'Username is required' : null,
          password: !password ? 'Password is required' : null
        }
      });
    }

    // Validate username format (alphanumeric, 3-20 characters)
    if (!/^[a-zA-Z0-9]{3,20}$/.test(username)) {
      return res.status(400).json({ 
        message: 'Invalid username format',
        details: 'Username must be 3-20 characters long and contain only letters and numbers'
      });
    }

    // Validate password strength (at least 6 characters)
    if (password.length < 6) {
      return res.status(400).json({ 
        message: 'Password too weak',
        details: 'Password must be at least 6 characters long'
      });
    }
    
    // Check if username already exists
    if (users.find(user => user.username === username)) {
      return res.status(400).json({ 
        message: 'Username already exists',
        details: 'Please choose a different username'
      });
    }

    // Hash password and create user
    const hashedPassword = await bcrypt.hash(password, 10);
    users.push({ 
      username, 
      email: email || '',
      password: hashedPassword,
      spotifyAccessToken: null,
      spotifyRefreshToken: null
    });
    
    // Save users to file
    saveUsers();
    
    console.log(`User registered successfully: ${username}`);
    res.status(201).json({ 
      message: 'User registered successfully',
      username: username
    });
  } catch (error) {
    console.error('Registration error:', error);
    res.status(500).json({ 
      message: 'Error registering user',
      error: error.message 
    });
  }
});

app.post('/api/login', async (req, res) => {
  try {
    const { username, password } = req.body;
    const user = users.find(u => u.username === username);

    if (!user) {
      return res.status(400).json({ 
        message: 'User not found',
        details: 'Please check your username and try again'
      });
    }

    const validPassword = await bcrypt.compare(password, user.password);
    if (!validPassword) {
      return res.status(400).json({ 
        message: 'Invalid password',
        details: 'Please check your password and try again'
      });
    }

    const token = jwt.sign({ username: user.username }, JWT_SECRET);
    res.json({ 
      token,
      username: user.username
    });
  } catch (error) {
    console.error('Login error:', error);
    res.status(500).json({ 
      message: 'Error logging in',
      error: error.message 
    });
  }
});

// Spotify authentication routes
app.get('/api/spotify/login', (req, res) => {
  const scopes = ['user-read-private', 'user-read-email', 'user-top-read', 'playlist-read-private'];
  res.redirect(spotifyApi.createAuthorizeURL(scopes));
});

app.get('/api/spotify/callback', async (req, res) => {
  const { code } = req.query;
  try {
    const data = await spotifyApi.authorizationCodeGrant(code);
    const { access_token, refresh_token } = data.body;
    
    // Store the tokens in the user's session
    const user = users.find(u => u.username === req.query.state);
    if (user) {
      user.spotifyAccessToken = access_token;
      user.spotifyRefreshToken = refresh_token;
    }

    // Set the tokens for the API
    spotifyApi.setAccessToken(access_token);
    spotifyApi.setRefreshToken(refresh_token);

    // Redirect back to the frontend with the tokens
    res.redirect(`http://localhost:3000/chatbot?spotify_token=${access_token}`);
  } catch (error) {
    console.error('Error getting tokens:', error);
    res.redirect('http://localhost:3000/error');
  }
});

// Refresh Spotify token
const refreshSpotifyToken = async (refreshToken) => {
  try {
    spotifyApi.setRefreshToken(refreshToken);
    const data = await spotifyApi.refreshAccessToken();
    const { access_token } = data.body;
    spotifyApi.setAccessToken(access_token);
    return access_token;
  } catch (error) {
    console.error('Error refreshing token:', error);
    return null;
  }
};
const tokenizer = new natural.WordTokenizer();

function isMeaningfulText(text) {
  const tokens = tokenizer.tokenize(text.toLowerCase());
  if (tokens.length === 0) return false;

  const englishWords = tokens.filter(w => natural.WordNet && w.length > 2);
  return englishWords.length / tokens.length > 0.4;
}

function isMeaningfulText(text) {
  if (!text) return false;

  const cleaned = text.toLowerCase().replace(/[^a-z\s]/g, '');
  const words = cleaned.split(/\s+/).filter(Boolean);

  // No valid words
  if (words.length === 0) return false;

  // Single long random token
  if (words.length === 1 && words[0].length > 8) return false;

  // Vowel check (filters gibberish)
  const vowelCount = (cleaned.match(/[aeiou]/g) || []).length;
  if (vowelCount / cleaned.length < 0.25) return false;

  return true;
}

app.post('/api/chat', async (req, res) => {
  const { text } = req.body;

  // 🔴 BLOCK MEANINGLESS INPUT
  if (!isMeaningfulText(text)) {
    return res.json({
      response: "⚠️ The content you entered is not proper. Please enter a meaningful sentence.",
      emotion: "invalid",
      showPlaylist: false,
      songs: []
    });
  }

  // ✅ ONLY NOW do sentiment analysis
  const sentimentScore = analyzeSentiment(text);
  ...
});



// Helper function to get recommendation text
function getRecommendationText(sentiment, text) {
  const responses = {
    positive: [
      "I can feel your positive energy! Here are some upbeat songs to match your mood 🎵",
      "Your enthusiasm is contagious! Let's keep that energy going with these songs 🎵",
      "That's the spirit! Here are some feel-good tracks to keep you smiling 🎵",
      "Your positive vibes are amazing! Here are some songs to match your mood 🎵",
      "I love your optimistic attitude! Here are some songs to keep you going 🎵"
    ],
    negative: [
      "I understand you're feeling down. Here are some calming songs to help you feel better 🎵",
      "It's okay to feel this way. These songs might help lift your spirits 🎵",
      "I hear you. Here are some soothing tracks to help you through this 🎵",
      "Let's try to brighten your day with these comforting songs 🎵",
      "I'm here for you. Here are some songs that might help 🎵"
    ],
    neutral: [
      "I see you're feeling balanced. Here are some songs to match your mood 🎵",
      "You seem to be in a steady mood. Here are some songs to keep you going 🎵",
      "Here are some songs that might resonate with your current state 🎵",
      "Let's explore some music that matches your vibe 🎵",
      "Here are some songs to accompany your thoughts 🎵"
    ]
  };

  // Select a random response based on sentiment
  const category = sentiment > 0 ? 'positive' : sentiment < 0 ? 'negative' : 'neutral';
  const randomIndex = Math.floor(Math.random() * responses[category].length);
  return responses[category][randomIndex];
}

// Helper function to get seed tracks based on sentiment
async function getSeedTracks(sentiment) {
  try {
    let seedTracks = [];
    const playlists = {
      positive: [
        { id: '37i9dQZF1DX9uKNf5jGX6m', name: 'Mood Booster', genre: 'Pop' },
        { id: '37i9dQZF1DX4eRPd9frC1m', name: 'Energy Booster', genre: 'Dance' },
        { id: '37i9dQZF1DX0XUsuxWHRQd', name: 'Today\'s Top Hits', genre: 'Pop' },
        { id: '37i9dQZF1DX4JAvHpjipBk', name: 'New Music Friday', genre: 'Pop' },
        { id: '37i9dQZF1DXcBWIGoYBM5M', name: 'Global Top 50', genre: 'Pop' }
      ],
      negative: [
        { id: '37i9dQZF1DX7qK8ma5wgG1', name: 'Sad Songs', genre: 'Pop' },
        { id: '37i9dQZF1DX4wta20PHgwo', name: 'Peaceful Piano', genre: 'Classical' },
        { id: '37i9dQZF1DX3Ogo9pFvBkY', name: 'Chill Vibes', genre: 'Chill' },
        { id: '37i9dQZF1DX7qK8ma5wgG1', name: 'Moody Mix', genre: 'Pop' },
        { id: '37i9dQZF1DX4wta20PHgwo', name: 'Sleep', genre: 'Ambient' }
      ],
      neutral: [
        { id: '37i9dQZF1DX4JAvHpjipBk', name: 'New Music', genre: 'Pop' },
        { id: '37i9dQZF1DX0XUsuxWHRQd', name: 'RapCaviar', genre: 'Hip Hop' },
        { id: '37i9dQZF1DXcBWIGoYBM5M', name: 'Today\'s Top Hits', genre: 'Pop' },
        { id: '37i9dQZF1DX4JAvHpjipBk', name: 'Discover Weekly', genre: 'Mixed' },
        { id: '37i9dQZF1DX0XUsuxWHRQd', name: 'Global Top 50', genre: 'Pop' }
      ]
    };

    const category = sentiment > 0 ? 'positive' : sentiment < 0 ? 'negative' : 'neutral';
    const categoryPlaylists = playlists[category];
    const randomPlaylist = categoryPlaylists[Math.floor(Math.random() * categoryPlaylists.length)];
    
    try {
      const response = await spotifyApi.getPlaylistTracks(randomPlaylist.id);
      if (response.body && response.body.items && response.body.items.length > 0) {
        seedTracks = response.body.items.slice(0, 5).map(item => item.track.id);
      } else {
        console.error('No tracks found in playlist:', randomPlaylist.id);
        return {
          tracks: [],
          playlistName: null,
          genre: null
        };
      }
    } catch (playlistError) {
      console.error('Error fetching playlist:', playlistError);
      // Try a fallback playlist
      const fallbackPlaylist = {
        positive: '37i9dQZF1DX9uKNf5jGX6m', // Mood Booster
        negative: '37i9dQZF1DX7qK8ma5wgG1', // Sad Songs
        neutral: '37i9dQZF1DX4JAvHpjipBk'   // New Music
      };
      
      try {
        const fallbackResponse = await spotifyApi.getPlaylistTracks(fallbackPlaylist[category]);
        if (fallbackResponse.body && fallbackResponse.body.items && fallbackResponse.body.items.length > 0) {
          seedTracks = fallbackResponse.body.items.slice(0, 5).map(item => item.track.id);
          randomPlaylist.name = 'Fallback Playlist';
          randomPlaylist.genre = 'Mixed';
        } else {
          console.error('No tracks found in fallback playlist');
          return {
            tracks: [],
            playlistName: null,
            genre: null
          };
        }
      } catch (fallbackError) {
        console.error('Error fetching fallback playlist:', fallbackError);
        return {
          tracks: [],
          playlistName: null,
          genre: null
        };
      }
    }

    return {
      tracks: seedTracks,
      playlistName: randomPlaylist.name,
      genre: randomPlaylist.genre
    };
  } catch (error) {
    console.error('Error getting seed tracks:', error);
    return {
      tracks: [],
      playlistName: null,
      genre: null
    };
  }
}

// Helper function to handle casual conversation
async function handleCasualChat(text, spotifyApi, user) {
  const greetings = {
    patterns: [
      /^(hi|hello|hey|greetings|good (morning|afternoon|evening|day))/i,
      /^(how are you|how's it going|what's up|what's new|how you are)/i,
      /^(bye|goodbye|see you|take care|good byee)/i,
      /^(thanks|thank you|appreciate it)/i,
      /^(help|can you help|what can you do)/i,
      /^(i want|i need|i would like) (music|songs|playlist|recommendations)/i
    ],
    responses: {
      greeting: [
        "👋 Hey there! I'm so happy to see you! Want to explore some music together? I've got some amazing tunes picked just for you! 🎵",
        "✨ Welcome back! Ready for a musical adventure? I've been saving some special songs just for this moment! 🎶",
        "🌟 Hi friend! Let's make today amazing with some fantastic music! What kind of mood are we celebrating? 🎉",
        "💫 Hello! I'm thrilled you're here! Shall we discover some awesome tunes together? 🎧"
      ],
      howAreYou: [
        "🌈 I'm having a wonderful day, thanks for asking! But I'm more interested in YOU - how are you feeling? Let's find the perfect soundtrack for your mood! 🎵",
        "✨ I'm fantastic, and even better now you're here! How about you? I'd love to match your mood with some amazing music! 🎶",
        "🌟 I'm great! But let's talk about you - what kind of day are you having? I've got the perfect playlist for any mood! 🎧",
        "💫 I'm wonderful! But I'm here for YOU - tell me how you're feeling, and I'll find some songs that speak to your soul! 🎵"
      ],
      goodbye: [
        "🌟 Goodbye for now! Remember, I'm always here with the perfect song for any moment in your day! Come back soon! 🎵",
        "✨ Take care! Can't wait for our next musical adventure together! Your next perfect song is just waiting to be discovered! 🎶",
        "👋 Until next time! Keep your spirits high and your music higher! See you soon! 🎧",
        "💫 Farewell for now! Remember, every mood deserves its own soundtrack - I'll be here when you need your next musical boost! 🎵"
      ],
      thanks: [
        "🌟 You're so welcome! It brings me joy to help you find the perfect music for every moment! Ready for more musical discoveries? 🎵",
        "✨ The pleasure is all mine! Nothing makes me happier than connecting you with songs that speak to your soul! What mood shall we explore next? 🎶",
        "💫 Anytime! Your musical journey is important to me! Shall we find more songs that make your heart sing? 🎧",
        "🎉 Thank YOU for letting me be part of your musical adventure! Ready to discover more amazing tunes? 🎵"
      ],
      help: [
        "🎵 I'm your personal music mood matcher! Here's what we can do together:\n\n🎧 Chat about how you're feeling\n🎶 Find songs that match your mood\n✨ Discover new music you'll love\n💫 Create the perfect soundtrack for any moment\n\nWhat sounds good to you? 🌟",
        "✨ Let me be your musical companion! I can:\n\n🎵 Turn your feelings into fantastic playlists\n🎶 Help you discover new favorite songs\n🎧 Chat about music and moods\n💫 Find the perfect tune for any emotion\n\nWhat shall we explore first? 🌟"
      ],
      positive: [
        "🌟 Your happiness is radiating! Let me amplify your joy with some upbeat tunes that'll make you want to dance! 💃",
        "✨ What a wonderful mood you're in! I've got the perfect playlist to keep your spirits soaring! 🎵",
        "🎉 Your positive energy is contagious! Here's a collection of feel-good songs to match your beautiful spirit! 🌈",
        "☀️ Loving this happy vibe! Get ready for some amazing tracks that'll make your heart sing! 🎶",
        "💫 Your joy is lighting up the room! Let's keep this fantastic mood going with some uplifting beats! 🎵"
      ],
      negative: [
        "🫂 I hear you, and I'm here for you. I've carefully chosen some songs that might help lift your spirits gently... 💜",
        "🌧️ It's okay to feel this way. Let me share some comforting melodies that might help you feel less alone... 🎵",
        "💗 Your feelings matter. I've selected some special songs that understand exactly what you're going through... 🎶",
        "🌅 Even in darker moments, music can be a faithful companion. Here are some songs to walk with you... ✨",
        "🤗 Sometimes music says what words can't. These songs might help express what you're feeling... 💫"
      ],
      moodExpression: [
        "🌟 Your happiness is radiating! Let me amplify your joy with some upbeat tunes that'll make you want to dance! 💃",
        "✨ What a wonderful mood you're in! I've got the perfect playlist to keep your spirits soaring! 🎵",
        "🎉 Your positive energy is contagious! Here's a collection of feel-good songs to match your beautiful spirit! 🌈",
        "☀️ Loving this happy vibe! Get ready for some amazing tracks that'll make your heart sing! 🎶",
        "💫 Your joy is lighting up the room! Let's keep this fantastic mood going with some uplifting beats! 🎵"
      ],
      musicRequest: [
        "🎊 Your enthusiasm is through the roof! Let's celebrate with these amazing tracks! 🎉",
        "⭐ You're absolutely glowing! These high-energy songs will match your incredible vibe! 💫",
        "🌟 Your excitement is contagious! Get ready for some fantastic tunes to amplify that feeling! 🎵",
        "✨ Love this energy! These songs will keep your spirits sky-high! 🎶",
        "🎈 Let's keep this celebration going with some perfect party tracks! 🎸"
      ]
    }
  };

  // Check for casual conversation patterns
  for (const pattern of greetings.patterns) {
    if (pattern.test(text)) {
      let response = {
        type: 'casual',
        showPlaylist: false,
        songs: [],
        spotifyConnected: false,
        playlistInfo: null
      };

      // Handle positive sentiment words
      if (pattern === greetings.patterns[5] || text.match(/^(good|great|awesome|wonderful|excellent)/i)) {
        response.response = greetings.responses.positive[Math.floor(Math.random() * greetings.responses.positive.length)];
        response.showPlaylist = true;
        
        // Check if user exists and has Spotify token
        if (user && user.spotifyAccessToken) {
          console.log("Getting positive mood songs for user:", user.username);
          response.spotifyConnected = true;
          try {
            spotifyApi.setAccessToken(user.spotifyAccessToken);
            const { tracks: seedTracks, playlistName, genre } = await getSeedTracks(0.5);
            console.log("Got seed tracks:", seedTracks ? seedTracks.length : 0);
            
            if (seedTracks && seedTracks.length > 0) {
              const spotifyResponse = await spotifyApi.getRecommendations({
                limit: 5,
                seed_tracks: seedTracks,
                target_valence: 0.8,
                target_energy: 0.8,
                target_danceability: 0.8,
                market: 'US'
              });
              
              console.log("Got Spotify recommendations:", 
                spotifyResponse && spotifyResponse.body && spotifyResponse.body.tracks ? 
                spotifyResponse.body.tracks.length : 0);
              
              if (spotifyResponse && spotifyResponse.body && spotifyResponse.body.tracks) {
                response.songs = spotifyResponse.body.tracks.map(track => ({
                  name: track.name,
                  artist: track.artists[0].name,
                  external_url: track.external_urls.spotify,
                  album_art: track.album.images[0]?.url || 'https://via.placeholder.com/300',
                  popularity: track.popularity,
                  duration_ms: track.duration_ms,
                  preview_url: track.preview_url,
                  album_name: track.album.name,
                  release_date: track.album.release_date,
                  duration_formatted: formatDuration(track.duration_ms),
                  genres: track.artists[0].genres || [],
                  explicit: track.explicit,
                  popularity_percentage: Math.round((track.popularity / 100) * 100)
                }));
                
                console.log("Mapped songs for response:", response.songs.length);
                
                response.playlistInfo = {
                  name: playlistName || 'Happy Vibes',
                  genre: genre || 'Pop',
                  mood: 'Positive',
                  totalTracks: response.songs.length,
                  averagePopularity: Math.round(response.songs.reduce((acc, track) => acc + track.popularity, 0) / response.songs.length)
                };
              }
            }
          } catch (error) {
            console.error('Error getting recommendations:', error);
            // If there's an error, try to refresh the token
            if (user.spotifyRefreshToken) {
              try {
                const newAccessToken = await refreshSpotifyToken(user.spotifyRefreshToken);
                if (newAccessToken) {
                  user.spotifyAccessToken = newAccessToken;
                  // Retry getting recommendations with new token
                  spotifyApi.setAccessToken(newAccessToken);
                  const { tracks: seedTracks, playlistName, genre } = await getSeedTracks(0.5);
                  if (seedTracks && seedTracks.length > 0) {
                    const spotifyResponse = await spotifyApi.getRecommendations({
                      limit: 5,
                      seed_tracks: seedTracks,
                      target_valence: 0.8,
                      target_energy: 0.8,
                      target_danceability: 0.8,
                      market: 'US'
                    });
                    if (spotifyResponse && spotifyResponse.body && spotifyResponse.body.tracks) {
                      response.songs = spotifyResponse.body.tracks.map(track => ({
                        name: track.name,
                        artist: track.artists[0].name,
                        external_url: track.external_urls.spotify,
                        album_art: track.album.images[0]?.url || 'https://via.placeholder.com/300',
                        popularity: track.popularity,
                        duration_ms: track.duration_ms,
                        preview_url: track.preview_url,
                        album_name: track.album.name,
                        release_date: track.album.release_date,
                        duration_formatted: formatDuration(track.duration_ms),
                        genres: track.artists[0].genres || [],
                        explicit: track.explicit,
                        popularity_percentage: Math.round((track.popularity / 100) * 100)
                      }));
                      response.playlistInfo = {
                        name: playlistName || 'Happy Vibes',
                        genre: genre || 'Pop',
                        mood: 'Positive',
                        totalTracks: response.songs.length,
                        averagePopularity: Math.round(response.songs.reduce((acc, track) => acc + track.popularity, 0) / response.songs.length)
                      };
                    }
                  }
                }
              } catch (refreshError) {
                console.error('Error refreshing token:', refreshError);
              }
            }
          }
        } else {
          console.log("User not connected to Spotify:", user ? "No access token" : "No user");
        }
      }
      // Handle negative sentiment words
      else if (pattern === greetings.patterns[6] || text.match(/^(bad|terrible|awful|horrible|sad)/i)) {
        response.response = greetings.responses.negative[Math.floor(Math.random() * greetings.responses.negative.length)];
        response.showPlaylist = true;
        if (user && user.spotifyAccessToken) {
          response.spotifyConnected = true;
          try {
            spotifyApi.setAccessToken(user.spotifyAccessToken);
            const { tracks: seedTracks, playlistName, genre } = await getSeedTracks(-0.5);
            const spotifyResponse = await spotifyApi.getRecommendations({
              limit: 5,
              seed_tracks: seedTracks,
              target_valence: 0.2,
              target_energy: 0.3,
              target_danceability: 0.3,
              market: 'US'
            });
            if (spotifyResponse && spotifyResponse.body && spotifyResponse.body.tracks) {
            response.songs = spotifyResponse.body.tracks.map(track => ({
              name: track.name,
              artist: track.artists[0].name,
              external_url: track.external_urls.spotify,
                album_art: track.album.images[0]?.url || 'https://via.placeholder.com/300',
              popularity: track.popularity,
              duration_ms: track.duration_ms,
              preview_url: track.preview_url,
              album_name: track.album.name,
              release_date: track.album.release_date,
              duration_formatted: formatDuration(track.duration_ms),
              genres: track.artists[0].genres || [],
              explicit: track.explicit,
              popularity_percentage: Math.round((track.popularity / 100) * 100)
            }));
            response.playlistInfo = {
              name: playlistName || 'Calming Vibes',
              genre: genre || 'Chill',
              mood: 'Negative',
              totalTracks: response.songs.length,
              averagePopularity: Math.round(response.songs.reduce((acc, track) => acc + track.popularity, 0) / response.songs.length)
            };
            }
          } catch (error) {
            console.error('Error getting recommendations:', error);
          }
        }
      }
      // Handle other patterns
      else {
        if (pattern === greetings.patterns[0]) {
          response.response = greetings.responses.greeting[Math.floor(Math.random() * greetings.responses.greeting.length)];
        } else if (pattern === greetings.patterns[1]) {
          response.response = greetings.responses.howAreYou[Math.floor(Math.random() * greetings.responses.howAreYou.length)];
        } else if (pattern === greetings.patterns[2]) {
          response.response = greetings.responses.goodbye[Math.floor(Math.random() * greetings.responses.goodbye.length)];
        } else if (pattern === greetings.patterns[3]) {
          response.response = greetings.responses.thanks[Math.floor(Math.random() * greetings.responses.thanks.length)];
        } else if (pattern === greetings.patterns[4]) {
          response.response = greetings.responses.help[Math.floor(Math.random() * greetings.responses.help.length)];
      } else if (pattern === greetings.patterns[7]) {
        response.response = greetings.responses.moodExpression[Math.floor(Math.random() * greetings.responses.moodExpression.length)];
        response.showPlaylist = true;
        if (user && user.spotifyAccessToken) {
          response.spotifyConnected = true;
          try {
            spotifyApi.setAccessToken(user.spotifyAccessToken);
            const { tracks: seedTracks, playlistName, genre } = await getSeedTracks(0);
            const spotifyResponse = await spotifyApi.getRecommendations({
              limit: 5,
              seed_tracks: seedTracks,
              target_valence: 0.5,
              target_energy: 0.5,
              target_danceability: 0.5,
              market: 'US'
            });
              if (spotifyResponse && spotifyResponse.body && spotifyResponse.body.tracks) {
            response.songs = spotifyResponse.body.tracks.map(track => ({
              name: track.name,
              artist: track.artists[0].name,
              external_url: track.external_urls.spotify,
                  album_art: track.album.images[0]?.url || 'https://via.placeholder.com/300',
              popularity: track.popularity,
              duration_ms: track.duration_ms,
              preview_url: track.preview_url,
              album_name: track.album.name,
              release_date: track.album.release_date,
              duration_formatted: formatDuration(track.duration_ms),
              genres: track.artists[0].genres || [],
              explicit: track.explicit,
              popularity_percentage: Math.round((track.popularity / 100) * 100)
            }));
            response.playlistInfo = {
              name: playlistName || 'Mood Mix',
              genre: genre || 'Mixed',
              mood: 'Neutral',
              totalTracks: response.songs.length,
              averagePopularity: Math.round(response.songs.reduce((acc, track) => acc + track.popularity, 0) / response.songs.length)
            };
              }
          } catch (error) {
            console.error('Error getting recommendations:', error);
          }
        }
      } else if (pattern === greetings.patterns[8]) {
        response.response = greetings.responses.musicRequest[Math.floor(Math.random() * greetings.responses.musicRequest.length)];
        response.showPlaylist = true;
        if (user && user.spotifyAccessToken) {
          response.spotifyConnected = true;
          try {
            spotifyApi.setAccessToken(user.spotifyAccessToken);
            const { tracks: seedTracks, playlistName, genre } = await getSeedTracks(0);
            const spotifyResponse = await spotifyApi.getRecommendations({
              limit: 5,
              seed_tracks: seedTracks,
              target_valence: 0.5,
              target_energy: 0.5,
              target_danceability: 0.5,
              market: 'US'
            });
              if (spotifyResponse && spotifyResponse.body && spotifyResponse.body.tracks) {
            response.songs = spotifyResponse.body.tracks.map(track => ({
              name: track.name,
              artist: track.artists[0].name,
              external_url: track.external_urls.spotify,
                  album_art: track.album.images[0]?.url || 'https://via.placeholder.com/300',
              popularity: track.popularity,
              duration_ms: track.duration_ms,
              preview_url: track.preview_url,
              album_name: track.album.name,
              release_date: track.album.release_date,
              duration_formatted: formatDuration(track.duration_ms),
              genres: track.artists[0].genres || [],
              explicit: track.explicit,
              popularity_percentage: Math.round((track.popularity / 100) * 100)
            }));
            response.playlistInfo = {
              name: playlistName || 'Music Mix',
              genre: genre || 'Mixed',
              mood: 'Mixed',
              totalTracks: response.songs.length,
              averagePopularity: Math.round(response.songs.reduce((acc, track) => acc + track.popularity, 0) / response.songs.length)
            };
              }
          } catch (error) {
            console.error('Error getting recommendations:', error);
            }
          }
        }
      }

      console.log("Final casual response:", {
        type: response.type,
        hasResponse: !!response.response,
        songCount: response.songs ? response.songs.length : 0,
        connectedToSpotify: response.spotifyConnected
      });
      
      return response;
    }
  }

  // If no casual conversation pattern matches, return null to indicate sentiment analysis should be performed
  return null;
}

// Add Python script paths
const VOICE_TO_TEXT_SCRIPT = path.join(__dirname, 'scripts', 'voice_to_text.py');
const FACE_EMOTION_SCRIPT = path.join(__dirname, 'scripts', 'face_emotion.py');

// Helper function to check if text is casual conversation
function isCasualConversation(text) {
  const casualPatterns = [
    /^(hi|hello|hey|greetings|good (morning|afternoon|evening|day))/i,
    /^(how are you|how's it going|what's up|what's new|how you are)/i,
    /^(bye|goodbye|see you|take care|good byee)/i,
    /^(thanks|thank you|appreciate it)/i,
    /^(help|can you help|what can you do)/i
  ];
  
  return casualPatterns.some(pattern => pattern.test(text));
}

// Helper function to get casual response
function getCasualResponse(text) {
  const responses = {
    greeting: [
      "👋 Hey there! I'm so happy to see you! Want to explore some music together? I've got some amazing tunes picked just for you! 🎵",
      "✨ Welcome back! Ready for a musical adventure? I've been saving some special songs just for this moment! 🎶",
      "🌟 Hi friend! Let's make today amazing with some fantastic music! What kind of mood are we celebrating? 🎉",
      "💫 Hello! I'm thrilled you're here! Shall we discover some awesome tunes together? 🎧"
    ],
    howAreYou: [
      "🌈 I'm having a wonderful day, thanks for asking! But I'm more interested in YOU - how are you feeling? Let's find the perfect soundtrack for your mood! 🎵",
      "✨ I'm fantastic, and even better now you're here! How about you? I'd love to match your mood with some amazing music! 🎶",
      "🌟 I'm great! But let's talk about you - what kind of day are you having? I've got the perfect playlist for any mood! 🎧",
      "💫 I'm wonderful! But I'm here for YOU - tell me how you're feeling, and I'll find some songs that speak to your soul! 🎵"
    ],
    goodbye: [
      "🌟 Goodbye for now! Remember, I'm always here with the perfect song for any moment in your day! Come back soon! 🎵",
      "✨ Take care! Can't wait for our next musical adventure together! Your next perfect song is just waiting to be discovered! 🎶",
      "👋 Until next time! Keep your spirits high and your music higher! See you soon! 🎧",
      "💫 Farewell for now! Remember, every mood deserves its own soundtrack - I'll be here when you need your next musical boost! 🎵"
    ],
    thanks: [
      "🌟 You're so welcome! It brings me joy to help you find the perfect music for every moment! Ready for more musical discoveries? 🎵",
      "✨ The pleasure is all mine! Nothing makes me happier than connecting you with songs that speak to your soul! What mood shall we explore next? 🎶",
      "💫 Anytime! Your musical journey is important to me! Shall we find more songs that make your heart sing? 🎧",
      "🎉 Thank YOU for letting me be part of your musical adventure! Ready to discover more amazing tunes? 🎵"
    ],
    help: [
      "🎵 I'm your personal music mood matcher! Here's what we can do together:\n\n🎧 Chat about how you're feeling\n🎶 Find songs that match your mood\n✨ Discover new music you'll love\n💫 Create the perfect soundtrack for any moment\n\nWhat sounds good to you? 🌟",
      "✨ Let me be your musical companion! I can:\n\n🎵 Turn your feelings into fantastic playlists\n🎶 Help you discover new favorite songs\n🎧 Chat about music and moods\n💫 Find the perfect tune for any emotion\n\nWhat shall we explore first? 🌟"
    ]
  };

  if (/^(hi|hello|hey|greetings|good (morning|afternoon|evening|day))/i.test(text)) {
    return responses.greeting[Math.floor(Math.random() * responses.greeting.length)];
  } else if (/^(how are you|how's it going|what's up|what's new|how you are)/i.test(text)) {
    return responses.howAreYou[Math.floor(Math.random() * responses.howAreYou.length)];
  } else if (/^(bye|goodbye|see you|take care|good byee)/i.test(text)) {
    return responses.goodbye[Math.floor(Math.random() * responses.goodbye.length)];
  } else if (/^(thanks|thank you|appreciate it)/i.test(text)) {
    return responses.thanks[Math.floor(Math.random() * responses.thanks.length)];
  } else if (/^(help|can you help|what can you do)/i.test(text)) {
    return responses.help[Math.floor(Math.random() * responses.help.length)];
  }
  
  return "✨ I'm here to be your musical companion! How are you feeling today? Let's find the perfect songs for your mood! 🎵";
}

// Helper function to get emotional response based on sentiment and emotion
function getEmotionalResponse(sentiment, emotion = null) {
  const responses = {
    happy: [
      "🌟 Your happiness is radiating! Let me amplify your joy with some upbeat tunes that'll make you want to dance! 💃",
      "✨ What a wonderful mood you're in! I've got the perfect playlist to keep your spirits soaring! 🎵",
      "🎉 Your positive energy is contagious! Here's a collection of feel-good songs to match your beautiful spirit! 🌈",
      "☀️ Loving this happy vibe! Get ready for some amazing tracks that'll make your heart sing! 🎶",
      "💫 Your joy is lighting up the room! Let's keep this fantastic mood going with some uplifting beats! 🎵"
    ],
    sad: [
      "🫂 I hear you, and I'm here for you. I've carefully chosen some songs that might help lift your spirits gently... 💜",
      "🌧️ It's okay to feel this way. Let me share some comforting melodies that might help you feel less alone... 🎵",
      "💗 Your feelings matter. I've selected some special songs that understand exactly what you're going through... 🎶",
      "🌅 Even in darker moments, music can be a faithful companion. Here are some songs to walk with you... ✨",
      "🤗 Sometimes music says what words can't. These songs might help express what you're feeling... 💫"
    ],
    angry: [
      "💪 I can feel your frustration! Here are some powerful tracks to help you channel that energy... 🎸",
      "⚡ Let's turn that anger into strength! These songs will help you express those intense feelings... 🎵",
      "🔥 Sometimes we need music that matches our fire! Here's a playlist that understands your passion... 🎶",
      "💥 Your emotions are valid! These tracks will help you process those strong feelings... 🎼",
      "⚔️ Channel that energy with these powerful songs - they're perfect for releasing tension! 🎵"
    ],
    anxious: [
      "🍃 Take a deep breath with me. These calming melodies might help ease your mind... 💫",
      "🌊 Let's find some peace together. I've chosen songs that can help you feel more grounded... 🎵",
      "🌸 When things feel overwhelming, these gentle tunes can be your anchor... ✨",
      "🕊️ Music can be a safe haven. Let these soothing tracks wrap around you like a warm hug... 🎶",
      "🌿 I've got some peaceful melodies that might help quiet those racing thoughts... 💭"
    ],
    excited: [
      "🎊 Your enthusiasm is through the roof! Let's celebrate with these amazing tracks! 🎉",
      "⭐ You're absolutely glowing! These high-energy songs will match your incredible vibe! 💫",
      "🌟 Your excitement is contagious! Get ready for some fantastic tunes to amplify that feeling! 🎵",
      "✨ Love this energy! These songs will keep your spirits sky-high! 🎶",
      "🎈 Let's keep this celebration going with some perfect party tracks! 🎸"
    ],
    neutral: [
      "✨ Let's explore some music together! I've picked some interesting tracks that might spark something in you... 🎵",
      "🌅 Sometimes the best discoveries happen when we're open to anything. Here are some songs that might surprise you... 🎶",
      "🎧 I've got some fantastic tunes that might add a little color to your day... 💫",
      "🌈 Ready for a musical journey? These songs might take you somewhere unexpected... ✨",
      "🎵 Let's find your perfect soundtrack together! Here are some gems I think you'll enjoy... 🎶"
    ]
  };

  // If we have a specific emotion, use that response
  if (emotion && responses[emotion]) {
    return responses[emotion][Math.floor(Math.random() * responses[emotion].length)];
  }

  // Otherwise, use sentiment to determine response
  if (sentiment > 0.6) return responses.happy[Math.floor(Math.random() * responses.happy.length)];
  if (sentiment > 0.2) return responses.excited[Math.floor(Math.random() * responses.excited.length)];
  if (sentiment < -0.6) return responses.sad[Math.floor(Math.random() * responses.sad.length)];
  if (sentiment < -0.2) return responses.angry[Math.floor(Math.random() * responses.angry.length)];
  return responses.neutral[Math.floor(Math.random() * responses.neutral.length)];
}

// Song recommendations for different emotions
const songRecommendations = {
  happy: [
    {
      name: "Happy",
      artist: "Pharrell Williams",
      album_art: "https://i.scdn.co/image/ab67616d0000b273e8107e6d9214baa81bb79bba",
      external_url: "https://open.spotify.com/track/60nZcImufyMA1MKQY3dcCH",
      preview_url: "https://p.scdn.co/mp3-preview/2f37da1d4221f40b9d1a98cd191f4d6f1646ad17"
    },
    {
      name: "Walking on Sunshine",
      artist: "Katrina & The Waves",
      album_art: "https://i.scdn.co/image/ab67616d0000b273c523c7c1d9d89c4d200c7890",
      external_url: "https://open.spotify.com/track/05wIrZSwuaVWhcv5FfqeH0"
    },
    {
      name: "Good Vibrations",
      artist: "The Beach Boys",
      album_art: "https://i.scdn.co/image/ab67616d0000b2739e1cfc756886ac782e363d79",
      external_url: "https://open.spotify.com/track/7tf2xZrFPH5VOX5uYxK7c4"
    }
  ],
  sad: [
    {
      name: "Someone Like You",
      artist: "Adele",
      album_art: "https://i.scdn.co/image/ab67616d0000b273295d0fb379a3a0f2094dd8a9",
      external_url: "https://open.spotify.com/track/4kflIGfjdZJW4ot2ioixTB"
    },
    {
      name: "All By Myself",
      artist: "Celine Dion",
      album_art: "https://i.scdn.co/image/ab67616d0000b273452d97f96b683125d5d11b17",
      external_url: "https://open.spotify.com/track/4TIqzdAssasqx3DAe6cG9J"
    },
    {
      name: "Yesterday",
      artist: "The Beatles",
      album_art: "https://i.scdn.co/image/ab67616d0000b273dc30583ba717007b00cceb25",
      external_url: "https://open.spotify.com/track/3BQHpFgAp4l80e1XslIjNI"
    }
  ],
  angry: [
    {
      name: "Break Stuff",
      artist: "Limp Bizkit",
      album_art: "https://i.scdn.co/image/ab67616d0000b273c8a11e48c91a982d086afc69",
      external_url: "https://open.spotify.com/track/5cZqsjF2fZC8PUe1hHAgY4"
    },
    {
      name: "Bulls On Parade",
      artist: "Rage Against The Machine",
      album_art: "https://i.scdn.co/image/ab67616d0000b273a9073707d9af036d961df914",
      external_url: "https://open.spotify.com/track/1zQEJNbtnTZONbsh5fYHgK"
    }
  ],
  excited: [
    {
      name: "Can't Hold Us",
      artist: "Macklemore & Ryan Lewis",
      album_art: "https://i.scdn.co/image/ab67616d0000b273cb876d6606e519ee5451ac6c",
      external_url: "https://open.spotify.com/track/3bidbhpOYeV4knp8AIu8Xn"
    },
    {
      name: "Don't Stop Me Now",
      artist: "Queen",
      album_art: "https://i.scdn.co/image/ab67616d0000b273056e90910cbaf5c5b892aeba",
      external_url: "https://open.spotify.com/track/7hQJA50XrCWABAu5v6QZ4i"
    }
  ],
  neutral: [
    {
      name: "Three Little Birds",
      artist: "Bob Marley & The Wailers",
      album_art: "https://i.scdn.co/image/ab67616d0000b273811bfdc4f53f8fa90baa6ee9",
      external_url: "https://open.spotify.com/track/6A7D7NvXDPu6Hw9OaWwDDN"
    },
    {
      name: "What a Wonderful World",
      artist: "Louis Armstrong",
      album_art: "https://i.scdn.co/image/ab67616d0000b273e4e0a2e01d6b19ae6dea7106",
      external_url: "https://open.spotify.com/track/29U7stRjqHU6rMiS8BfaI9"
    }
  ]
};

function getEmotionalSongs(emotion, sentiment) {
  // If we have a specific emotion, use that
  if (emotion && songRecommendations[emotion]) {
    return songRecommendations[emotion];
  }
  
  // Otherwise use sentiment score to determine category
  if (sentiment > 0.3) {
    return songRecommendations.happy;
  } else if (sentiment < -0.3) {
    return songRecommendations.sad;
  }
  
  return songRecommendations.neutral;
}

// Load face-api.js models
const loadModels = async () => {
  try {
    await faceapi.nets.tinyFaceDetector.loadFromDisk('./models');
    await faceapi.nets.faceLandmark68Net.loadFromDisk('./models');
    await faceapi.nets.faceRecognitionNet.loadFromDisk('./models');
    await faceapi.nets.faceExpressionNet.loadFromDisk('./models');
    console.log('Face detection models loaded successfully');
  } catch (error) {
    console.error('Error loading face detection models:', error);
  }
};

// Initialize models
loadModels();

// Function to detect emotions in an image
const detectEmotions = async (imagePath) => {
  try {
    console.log('Loading image from path:', imagePath);
    const image = await canvas.loadImage(imagePath);
    console.log('Image loaded successfully');

    // Detect faces and expressions
    const detections = await faceapi.detectAllFaces(image, 
      new faceapi.TinyFaceDetectorOptions())
      .withFaceLandmarks()
      .withFaceExpressions();

    console.log('Number of faces detected:', detections.length);

    if (detections.length === 0) {
      throw new Error('No face detected in the image');
    }

    // Get the first face's expressions
    const expressions = detections[0].expressions;
    console.log('Detected expressions:', expressions);

    // Find the dominant emotion
    let dominantEmotion = 'neutral';
    let maxConfidence = 0;

    for (const [emotion, confidence] of Object.entries(expressions)) {
      if (confidence > maxConfidence) {
        maxConfidence = confidence;
        dominantEmotion = emotion;
      }
    }

    console.log('Dominant emotion:', dominantEmotion, 'Confidence:', maxConfidence);

    return {
      emotion: dominantEmotion,
      confidence: maxConfidence,
      expressions: expressions
    };
  } catch (error) {
    console.error('Error in detectEmotions:', error);
    throw error;
  }
};

// Function to get Spotify API instance
const getSpotifyApi = async () => {
  const spotifyApi = new SpotifyWebApi({
    clientId: process.env.SPOTIFY_CLIENT_ID,
    clientSecret: process.env.SPOTIFY_CLIENT_SECRET,
    redirectUri: process.env.SPOTIFY_REDIRECT_URI
  });

  try {
    // Get client credentials
    const data = await spotifyApi.clientCredentialsGrant();
    spotifyApi.setAccessToken(data.body['access_token']);
    return spotifyApi;
  } catch (error) {
    console.error('Error getting Spotify access token:', error);
    throw error;
  }
};

// Function to get song recommendations based on emotion and sentiment
const getSongRecommendations = async (emotion, sentiment) => {
  try {
    // If no emotion or sentiment, return fallback songs
    if (!emotion && !sentiment) {
      return songRecommendations.neutral;
    }

    // Use predefined song recommendations based on emotion
    if (emotion && songRecommendations[emotion]) {
      return songRecommendations[emotion];
    }

    // If no specific emotion, use sentiment to determine category
    if (sentiment > 0.3) {
      return songRecommendations.happy;
    } else if (sentiment < -0.3) {
      return songRecommendations.sad;
    }

    return songRecommendations.neutral;
  } catch (error) {
    console.error('Error in getSongRecommendations:', error);
    return songRecommendations.neutral;
  }
};

// Update the analyze-sentiment endpoint
app.post('/api/analyze-sentiment', upload.single('file'), async (req, res) => {
  try {
    console.log('Received request body:', req.body);
    console.log('Received file:', req.file);

    let emotion = null;
    let sentiment = null;
    let sourceType = 'text';
    let message = '';
    let songs = [];

    // Handle different input types
    if (req.file) {
      sourceType = req.body.type || 'file';
      
      if (req.file.mimetype.startsWith('image/')) {
        try {
          const emotionResult = await detectEmotions(req.file.path);
          emotion = emotionResult.emotion;
          sentiment = emotionResult.confidence;
          console.log('Emotion detection result:', emotionResult);
          message = `Based on your current expression, here are some songs that might match your mood:`;
        } catch (error) {
          console.error('Error processing image:', error);
          if (error.message.includes('No face detected')) {
            message = "I couldn't detect a face in the image. Please make sure your face is clearly visible and try again.";
          } else if (error.message.includes('Unsupported image type')) {
            message = "The image format is not supported. Please try with a JPEG or PNG image.";
          } else {
            message = "I had trouble processing the image. Please try again.";
          }
          songs = songRecommendations.neutral;
        }
      } else if (req.file.mimetype.startsWith('audio/')) {
        // Handle audio input
        emotion = 'neutral';
        sentiment = 0.5;
        message = "Based on your voice message, here are some songs that might match your mood:";
      }
      
      // Clean up the uploaded file
      fs.unlink(req.file.path, (err) => {
        if (err) console.error('Error deleting file:', err);
      });
    }

    // Check if it's a casual conversation
    const isCasual = !req.file && (
      !req.body.text || 
      /^(hi|hello|hey|greetings|good (morning|afternoon|evening|day)|how are you|how's it going|what's up|what's new|how you are|bye|goodbye|see you|take care|good byee|thanks|thank you|appreciate it|help|can you help|what can you do)$/i.test(req.body.text)
    );

    // If no message was set yet, determine the response
    if (!message) {
      if (isCasual) {
        // Handle casual conversation
        if (/^(hi|hello|hey|greetings|good (morning|afternoon|evening|day))$/i.test(req.body.text)) {
          message = "👋 Hey there! I'm so happy to see you! Want to explore some music together? I've got some amazing tunes picked just for you! 🎵";
        } else if (/^(how are you|how's it going|what's up|what's new|how you are)$/i.test(req.body.text)) {
          message = "🌈 I'm having a wonderful day, thanks for asking! But I'm more interested in YOU - how are you feeling? Let's find the perfect soundtrack for your mood! 🎵";
        } else if (/^(bye|goodbye|see you|take care|good byee)$/i.test(req.body.text)) {
          message = "🌟 Goodbye for now! Remember, I'm always here with the perfect song for any moment in your day! Come back soon! 🎵";
        } else if (/^(thanks|thank you|appreciate it)$/i.test(req.body.text)) {
          message = "🌟 You're so welcome! It brings me joy to help you find the perfect music for every moment! Ready for more musical discoveries? 🎵";
        } else if (/^(help|can you help|what can you do)$/i.test(req.body.text)) {
          message = "🎵 I'm your personal music mood matcher! Here's what we can do together:\n\n🎧 Chat about how you're feeling\n🎶 Find songs that match your mood\n✨ Discover new music you'll love\n💫 Create the perfect soundtrack for any moment\n\nWhat sounds good to you? 🌟";
        } else {
          message = "✨ I'm here to be your musical companion! How are you feeling today? Let's find the perfect songs for your mood! 🎵";
        }
      } else if (req.body.text) {
        // Handle text-based emotional content
        const text = req.body.text.toLowerCase();
        if (text.includes('happy') || text.includes('joy') || text.includes('excited')) {
          message = "Based on your message, here are some songs that might match your mood:";
          emotion = 'happy';
        } else if (text.includes('sad') || text.includes('down') || text.includes('depressed')) {
          message = "Based on your message, here are some songs that might match your mood:";
          emotion = 'sad';
        } else if (text.includes('angry') || text.includes('mad') || text.includes('frustrated')) {
          message = "Based on your message, here are some songs that might match your mood:";
          emotion = 'angry';
        } else {
          message = "Based on your message, here are some songs that might match your mood:";
        }
      }
    }

    // Get song recommendations only if it's not a casual conversation
    if (!isCasual && songs.length === 0) {
      songs = await getSongRecommendations(emotion, sentiment);
    }

    res.json({
      message,
      emotion,
      sentiment,
      songs: isCasual ? [] : songs, // Don't send songs for casual conversations
      isCasual,
      sourceType
    });

  } catch (error) {
    console.error('Error in analyze-sentiment:', error);
    res.status(500).json({ 
      error: error.message || 'An error occurred while processing your request',
      details: process.env.NODE_ENV === 'development' ? error.stack : undefined
    });
  }
});

// Helper function to format duration
function formatDuration(ms) {
  const minutes = Math.floor(ms / 60000);
  const seconds = Math.floor((ms % 60000) / 1000);
  return `${minutes}:${seconds.toString().padStart(2, '0')}`;
}

// Helper function to get sentiment message
function getSentimentMessage(sentiment, sourceType, emotion) {
  if (sourceType === 'voice') {
    return `Based on your voice message, I recommend these songs.`;
  } else if (sourceType === 'video') {
    return `Based on your ${emotion || 'facial expression'}, I recommend these songs.`;
  } else {
    return sentiment > 0.5 
      ? "You seem to be in a great mood! Here are some uplifting songs:"
      : sentiment < -0.5
        ? "I sense you might be feeling down. Here are some songs to lift your spirits:"
        : "Here are some songs that might match your current mood:";
  }
}

const server = app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});

// Socket.IO setup for real-time communication
const io = socketIo(server, {
  cors: {
    origin: "http://localhost:3000",
    methods: ["GET", "POST"]
  }
});

io.on('connection', (socket) => {
  console.log('Client connected');

  socket.on('disconnect', () => {
    console.log('Client disconnected');
  });
}); 