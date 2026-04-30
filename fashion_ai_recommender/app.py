from flask import Flask, render_template, request, jsonify
import cv2
import numpy as np
import base64
import mediapipe as mp

app = Flask(__name__)

mp_face = mp.solutions.face_detection
face_detection = mp_face.FaceDetection(model_selection=0)

# 🧠 SKIN TONE ANIQLASH
def detect_skin_tone(avg_color):
    b, g, r = avg_color

    brightness = (r + g + b) / 3

    if brightness > 160:
        return "light"
    elif brightness > 100:
        return "medium"
    else:
        return "dark"

# 🎨 STYLE + COLOR LOGIC
def get_recommendation(skin_tone):

    # ELEGANT STYLE
    if skin_tone == "light":
        return {
            "style": "Elegant Style",
            "colors": ["Qora", "Oq", "Kumush", "Pastel pushti"],
            "outfits": ["Blazer", "Classic dress", "Slim coat"]
        }

    elif skin_tone == "medium":
        return {
            "style": "Elegant Style",
            "colors": ["Bej", "Jigarrang", "Olive", "To‘q ko‘k"],
            "outfits": ["Trench coat", "Formal shirt", "Suit"]
        }

    else:  # dark skin
        return {
            "style": "Elegant Style",
            "colors": ["Oltin", "Krem", "Qizil", "Emerald yashil"],
            "outfits": ["Luxury suit", "Long coat", "Traditional elegant wear"]
        }


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():

    data = request.json['image']

    img_data = base64.b64decode(data.split(',')[1])
    np_arr = np.frombuffer(img_data, np.uint8)
    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_detection.process(rgb)

    if not results.detections:
        return jsonify({"error": "Face topilmadi"})

    bbox = results.detections[0].location_data.relative_bounding_box

    h, w, _ = frame.shape
    x = int(bbox.xmin * w)
    y = int(bbox.ymin * h)
    w_box = int(bbox.width * w)
    h_box = int(bbox.height * h)

    x, y = max(0, x), max(0, y)

    face = frame[y:y+h_box, x:x+w_box]

    if face.size == 0:
        return jsonify({"error": "Yuz topilmadi"})

    avg_color = np.mean(face, axis=(0, 1))

    skin_tone = detect_skin_tone(avg_color)
    result = get_recommendation(skin_tone)

    return jsonify({
        "skin_tone": skin_tone,
        "style": result["style"],
        "colors": result["colors"],
        "outfits": result["outfits"]
    })


if __name__ == "__main__":
    app.run(debug=True)