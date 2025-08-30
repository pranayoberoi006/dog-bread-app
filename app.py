from flask import Flask, render_template, request, send_from_directory, jsonify
from tensorflow.keras.applications.mobilenet_v2 import MobileNetV2, preprocess_input, decode_predictions
from tensorflow.keras.preprocessing import image
import numpy as np
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads/'

# Load pre-trained MobileNetV2 model
model = MobileNetV2(weights='imagenet')

def predict_breed(img_path):
    img = image.load_img(img_path, target_size=(224, 224))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = preprocess_input(img_array)
    preds = model.predict(img_array)
    return decode_predictions(preds, top=1)[0][0][1]  # Top prediction

@app.route('/', methods=['GET', 'POST'])
def index():
    breed_name = None
    filename = None

    if request.method == 'POST' and 'dog_image' in request.files:
        file = request.files['dog_image']
        if file.filename != '':
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(filepath)
            filename = file.filename
            try:
                breed_name = predict_breed(filepath)
            except Exception as e:
                breed_name = "Error: could not predict"
                print("Prediction error:", e)
    return render_template('index.html', breed=breed_name, filename=filename)

# For live camera capture predictions
@app.route('/predict', methods=['POST'])
def predict():
    if 'dog_image' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    file = request.files['dog_image']
    if file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)
    breed_name = predict_breed(filepath)
    return jsonify({'breed': breed_name, 'filename': file.filename})
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))  # Use Render's PORT or default to 5000
    app.run(host="0.0.0.0", port=port, debug=False)
