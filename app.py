import os
import io
import uuid
import base64
from flask import Flask, request, send_file, jsonify, render_template
from openai import OpenAI

app = Flask(__name__)

# OpenAI API anahtarı ortam değişkeninden alınacak
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY)

EVENT_PROMPTS = {
    "samsuna_cikis": "A dramatic cinematic scene depicting the silhouette of a uniformed figure stepping onto the Samsun dock at sunrise, a large Turkish flag billowing behind him, gentle waves and seagulls in the misty morning—digital oil painting style.",
    "bayrak_toreni": "A photorealistic early-morning park scene where a diverse group of youth in sportswear solemnly raise a giant red Turkish flag; dewy grass, soft golden sunlight filtering through trees, respectful and hopeful atmosphere.",
    "genclik_kosusu": "Depict the youth running with hope and freedom in a 19 May-themed race, showing sky, nature, wind, and emotions vividly.",
    "halk_oyunlari": "A vibrant stage performance with young dancers in colorful folkloric costumes, performing Halay under red-white spotlights; Turkish flags draped around the stage, confetti in the air, festive and joyful style.",
    "mayis_kutlamalari": "19 May celebrations with cheerful people.",
    "tbmm_acilis": "A symbolic depiction of a historical assembly hall inspired by early 20th-century architecture, formally dressed figures representing delegates, sunlight illuminating the interior, reflecting unity and progress."
}

@app.route("/generate-image", methods=["POST"])
def generate_image_route():
    data = request.get_json()
    if not data or "event_key" not in data:
        return jsonify({"error": "Missing 'event_key'"}), 400

    event_key = data["event_key"]
    prompt = EVENT_PROMPTS.get(event_key)
    if not prompt:
        return jsonify({"error": f"Unknown event key: {event_key}"}), 400

    try:
        result = client.images.generate(
            model="gpt-image-1",
            prompt=prompt
        )
        b64_image = result.data[0].b64_json
        img_bytes = base64.b64decode(b64_image)

    except Exception as e:
        return jsonify({"error": f"Error generating image: {e}"}), 500

    return send_file(
        io.BytesIO(img_bytes),
        mimetype="image/png",
        download_name=f"{event_key}_{uuid.uuid4()}.png",
        as_attachment=False
    )

@app.route("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
