# Sentiment-Based Song Recommendation Chatbot

A web-based chatbot that analyzes user emotions through text, voice, and video inputs to recommend appropriate songs based on their mood.

## Features

- User authentication with secure login and registration
- Text-based sentiment analysis
- Voice input support
- Video input support
- Real-time chat interface
- Modern and responsive UI
- Local storage for session management

## Prerequisites

- Node.js (v14 or higher)
- npm (v6 or higher)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd sentiment-song-recommender
```

2. Install backend dependencies:
```bash
npm install
npm install face-api.js canvas
 pip install SpeechRecognition opencv-python keras numpy
```

3. Install frontend dependencies:
```bash
cd client
npm install
```

4. Create a `.env` file in the root directory:
```
PORT=5000
JWT_SECRET=your-secret-key
```

## Running the Application

1. Start the backend server:
```bash
npm start
```

2. In a new terminal, start the frontend development server:
```bash
cd client
npm start
```

3. Open your browser and navigate to `http://localhost:3000`

## Usage

1. Register a new account or login with existing credentials
2. Navigate to the chatbot interface
3. Choose your preferred input method:
   - Type text messages
   - Use voice input by clicking the microphone icon
   - Use video input by clicking the camera icon
4. The chatbot will analyze your input and recommend songs based on your mood

## Technologies Used

- Frontend:
  - React.js
  - Material-UI
  - Axios
  - Socket.IO Client

- Backend:
  - Node.js
  - Express.js
  - Natural.js (for sentiment analysis)
  - Socket.IO
  - JWT for authentication

## Security Features

- Password hashing with bcrypt
- JWT-based authentication
- Protected API routes
- Secure session management
- Input validation and sanitization

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details. 