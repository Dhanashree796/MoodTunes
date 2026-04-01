from flask import Flask, render_template, request, jsonify, send_file
import base64
import os
import traceback
from utils.emotion_detection import detect_emotion_from_frame, detect_emotion_from_text
from generate_music import generate_track

app = Flask(__name__)

# --- PAGE ROUTES ---
@app.route('/')
def index(): return render_template('index.html')
@app.route('/generate')
def generate_page(): return render_template('generate.html')
@app.route('/about')
def about(): return render_template('about.html')
@app.route('/howitworks')
def howitworks(): return render_template('howitworks.html')
@app.route('/faqs')
def faqs(): return render_template('faqs.html')
@app.route('/contact')
def contact(): return render_template('contact.html')

# --- API ROUTES ---
@app.route('/api/detect', methods=['POST'])
def detect():
    try:
        data = request.json
        if not data or 'image' not in data:
            return jsonify({"success": False, "error": "No image payload provided."}), 200
            
        image_data = data['image']
        
        if ',' in image_data:
            image_data = image_data.split(',')[1]
            
        # FIXED: Dynamically repair broken Base64 padding from the browser
        image_data += "=" * ((4 - len(image_data) % 4) % 4)
            
        try:
            image_bytes = base64.b64decode(image_data)
        except Exception as b64_err:
            print(f"Base64 Decode Error: {b64_err}")
            return jsonify({"success": False, "error": "Corrupted image formatting."}), 200
            
        result = detect_emotion_from_frame(image_bytes)
        return jsonify(result), 200
        
    except Exception as e:
        print(f"CRITICAL Detection API Error: {e}")
        traceback.print_exc()  # This prints the exact red error line in your terminal
        return jsonify({"success": False, "error": "Backend server crash protected."}), 200

@app.route('/api/detect_text', methods=['POST'])
def detect_text():
    try:
        data = request.json
        if not data:
            return jsonify({"success": False, "error": "Empty payload."}), 200
            
        text = data.get('text', '').strip()
        if not text:
            return jsonify({"success": False, "error": "No text provided."}), 200
            
        result = detect_emotion_from_text(text)
        return jsonify(result), 200
        
    except Exception as e:
        print(f"CRITICAL Text API Error: {e}")
        return jsonify({"success": False, "error": "Backend server crash protected."}), 200

@app.route('/api/generate', methods=['POST'])
def generate():
    try:
        data = request.json
        if not data:
            return jsonify({"error": "Empty generation payload."}), 400
            
        emotion_id = int(data.get('emotion_id', 3))
        style_id = int(data.get('style_id', 0))
        intensity = float(data.get('intensity', 5.0))
        creativity = float(data.get('creativity', 1.0))
        
        midi_path = generate_track(emotion_id, style_id, intensity, temperature=creativity, length=120)
        
        if midi_path and os.path.exists(midi_path):
            return jsonify({"status": "success", "midi_url": f"/api/download?file={midi_path}"})
            
        return jsonify({"error": "Music engine failed to save the track."}), 500
        
    except Exception as e:
        print(f"CRITICAL Generation API Error: {e}")
        traceback.print_exc()
        return jsonify({"error": "Internal synthesis engine error."}), 500

@app.route('/api/download', methods=['GET'])
def download():
    try:
        file_path = request.args.get('file')
        if file_path and os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        return "File not found", 404
    except Exception as e:
        print(f"Download Error: {e}")
        return "File delivery error", 500

if __name__ == '__main__':
    os.makedirs("generated_music", exist_ok=True)
    app.run(debug=True, port=5000)