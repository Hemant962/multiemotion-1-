import sys
import cv2
import numpy as np
from keras.models import load_model
import json

# Emotion labels
EMOTIONS = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']

def analyze_face_emotion(image_path):
    try:
        # Load the pre-trained model
        model = load_model('model/emotion_model.hdf5')
        
        # Load and preprocess the image
        image = cv2.imread(image_path)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            return {
                'emotion': 'unknown',
                'sentiment': 0
            }
        
        # Process the first face found
        (x, y, w, h) = faces[0]
        face = gray[y:y+h, x:x+w]
        face = cv2.resize(face, (48, 48))
        face = np.expand_dims(face, axis=0)
        face = np.expand_dims(face, axis=3)
        face = face / 255.0
        
        # Predict emotion
        predictions = model.predict(face)[0]
        emotion_index = np.argmax(predictions)
        emotion = EMOTIONS[emotion_index]
        
        # Calculate sentiment score
        sentiment_map = {
            'happy': 1.0,
            'surprise': 0.5,
            'neutral': 0.0,
            'sad': -0.5,
            'angry': -1.0,
            'fear': -0.8,
            'disgust': -0.7
        }
        
        sentiment = sentiment_map.get(emotion, 0.0)
        
        return {
            'emotion': emotion,
            'sentiment': sentiment
        }
        
    except Exception as e:
        print(f"Error analyzing face emotion: {str(e)}", file=sys.stderr)
        return {
            'emotion': 'unknown',
            'sentiment': 0
        }

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python face_emotion.py <image_file>", file=sys.stderr)
        sys.exit(1)
    
    image_file = sys.argv[1]
    result = analyze_face_emotion(image_file)
    print(json.dumps(result)) 