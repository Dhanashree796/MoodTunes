import cv2
import numpy as np
from deepface import DeepFace

def detect_emotion_from_frame(frame_bytes):
    """Ultra-Fast, Error-Proof Emotion Detector with JSON-safe Math."""
    try:
        np_arr = np.frombuffer(frame_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        
        if img is None or img.size == 0:
            return {"success": False, "error": "Empty or corrupted frame."}

        # Use OpenCV backend for speed
        result = DeepFace.analyze(
            img, 
            actions=['emotion'], 
            enforce_detection=True, 
            detector_backend='opencv', 
            silent=True
        )
        
        if isinstance(result, list):
            result = result[0]
            
        dominant = result.get('dominant_emotion', 'neutral')
        
        emotion_mapping = {
            'happy': 0, 'sad': 1, 'angry': 2, 'neutral': 3,
            'fear': 1, 'disgust': 2, 'surprise': 0
        }
        
        # FIXED: Cast numpy.float32 to standard Python floats so Flask doesn't crash!
        raw_probs = result.get('emotion', {})
        clean_probs = {k: float(v) for k, v in raw_probs.items()}
        
        return {
            'success': True,
            'label': dominant, 
            'id': emotion_mapping.get(dominant, 3), 
            'probabilities': clean_probs
        }
        
    except ValueError:
        return {"success": False, "error": "No face detected"}
    except Exception as e:
        print(f"DeepFace processing error: {e}")
        return {"success": False, "error": "Internal AI error"}


def detect_emotion_from_text(text):
    """Text Sentiment Analyzer"""
    try:
        if not text:
            return {"success": False, "error": "Invalid text input."}
            
        text = text.lower()
        happy_words = ['happy', 'joy', 'excited', 'great', 'awesome', 'good', 'love', 'fantastic', 'amazing']
        sad_words = ['sad', 'depressed', 'down', 'cry', 'tears', 'lonely', 'bad', 'miss', 'heartbreak']
        angry_words = ['angry', 'mad', 'furious', 'hate', 'rage', 'annoyed', 'frustrated', 'pissed']
        
        probs = {'happy': 0.0, 'sad': 0.0, 'angry': 0.0, 'fear': 0.0, 'disgust': 0.0, 'surprise': 0.0, 'neutral': 100.0}
        
        if any(word in text for word in angry_words):
            probs.update({'angry': 100.0, 'neutral': 0.0})
            return {'success': True, 'label': 'angry', 'id': 2, 'probabilities': probs}
            
        elif any(word in text for word in sad_words):
            probs.update({'sad': 100.0, 'neutral': 0.0})
            return {'success': True, 'label': 'sad', 'id': 1, 'probabilities': probs}
            
        elif any(word in text for word in happy_words):
            probs.update({'happy': 100.0, 'neutral': 0.0})
            return {'success': True, 'label': 'happy', 'id': 0, 'probabilities': probs}
            
        else:
            return {'success': True, 'label': 'calm', 'id': 3, 'probabilities': probs}
            
    except Exception as e:
        return {"success": False, "error": "Text processing failed."}