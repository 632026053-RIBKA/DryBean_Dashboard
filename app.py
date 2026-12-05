from flask import Flask, render_template, request, jsonify
import os

app = Flask(__name__)
print("STATIC FOLDER:", app.static_folder)
print("URL MAP:", app.url_map)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/predict", methods=["POST"])
def predict():
    # Endpoint siap dihubungkan dengan pipeline model terlatih.
    # Prediksi belum dijalankan karena file model .pkl/.joblib belum disertakan.
    payload = request.get_json(silent=True) or {}
    required = [
        "Area", "Perimeter", "MajorAxisLength", "MinorAxisLength",
        "AspectRation", "Eccentricity", "ConvexArea", "EquivDiameter",
        "Extent", "Solidity", "roundness", "Compactness",
        "ShapeFactor1", "ShapeFactor2", "ShapeFactor3", "ShapeFactor4"
    ]
    missing = [name for name in required if name not in payload or payload[name] in ("", None)]
    if missing:
        return jsonify({"ok": False, "message": "Lengkapi seluruh 16 fitur terlebih dahulu.", "missing": missing}), 400

    model_path = os.path.join("models", "drybean_pipeline.joblib")
    if not os.path.exists(model_path):
        return jsonify({
            "ok": False,
            "message": "Model prediksi belum dipasang. Unggah/simpan pipeline model terlatih sebagai models/drybean_pipeline.joblib."
        }), 503

    try:
        import joblib
        import pandas as pd
        model = joblib.load(model_path)
        row = {name: float(payload[name]) for name in required}
        X = pd.DataFrame([row])
        prediction = str(model.predict(X)[0])
        probabilities = {}
        if hasattr(model, "predict_proba"):
            probs = model.predict_proba(X)[0]
            classes = getattr(model, "classes_", [])
            probabilities = {str(c): round(float(p) * 100, 2) for c, p in zip(classes, probs)}
        return jsonify({"ok": True, "prediction": prediction, "probabilities": probabilities})
    except Exception as exc:
        return jsonify({"ok": False, "message": f"Gagal melakukan prediksi: {exc}"}), 500

if __name__ == "__main__":
    app.run(debug=True)
