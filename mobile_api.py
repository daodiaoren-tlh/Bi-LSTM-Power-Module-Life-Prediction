from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/mobile/predict', methods=['POST'])
def mobile_predict():
    # ... existing code ...
    return jsonify({"prediction": result, "status": "OK"})