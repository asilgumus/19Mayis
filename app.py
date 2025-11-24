import os
import io
import uuid
import base64
from flask import Flask, request, send_file, jsonify, render_template
from openai import OpenAI

app = Flask(__name__)

# API anahtarınızı ya ortam değişkeniyle tanımlayın ya direkt buraya yazın
# Güvenlik için ortam değişkeni kullanmak daha iyidir.
# Örneğin: export OPENAI_API_KEY='sk-proj-...'
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "YOUR KEY")

if not OPENAI_API_KEY or OPENAI_API_KEY == "YOUR API KEY":
    print("Uyarı: OPENAI_API_KEY ortam değişkeni ayarlanmamış veya varsayılan değer kullanılıyor.")
    print("Lütfen .env dosyası oluşturup içine OPENAI_API_KEY='sk-pr-...' şeklinde anahtarınızı ekleyin VEYA")
    print("bu scripti çalıştırmadan önce 'export OPENAI_API_KEY=your_api_key' komutunu çalıştırın.")

client = OpenAI(api_key=OPENAI_API_KEY)

EVENT_PROMPTS = {
    "samsuna_cikis": "A dramatic cinematic scene depicting the silhouette of a uniformed figure stepping onto the Samsun dock at sunrise, a large Turkish flag billowing behind him, gentle waves and seagulls in the misty morning—digital oil painting style.",
    "bayrak_toreni": "A photorealistic early-morning park scene where a diverse group of youth in sportswear solemnly raise a giant red Turkish flag; dewy grass, soft golden sunlight filtering through trees, respectful and hopeful atmosphere.",
    "genclik_kosusu": "Gençlik koşusunu güçlü, ilham verici ve duygusal bir şekilde betimle. Gençlerin umutla, özgürce ve tutkuyla koştuğu bir sahneyi anlat. Gökyüzü, doğa, rüzgar ve duygular gibi detayları kullanarak sahneyi canlandır. 19 mayıs temalı bir koşu olsun.",
    "halk_oyunlari": "A vibrant stage performance with young dancers in colorful folkloric costumes, performing Halay under red-white spotlights; Turkish flags draped around the stage, confetti in the air, festive and joyful style.",
    "mayis_kutlamalari": "19 mayıs kutlayan halkı coşkulu şekilde resmet.",
    "tbmm_acilis": "A symbolic and respectful depiction of a historical assembly hall inspired by early 20th-century architecture. The scene features formally dressed figures representing delegates of a new national assembly. The setting includes traditional design elements such as wooden benches and large windows, with sunlight gently illuminating the interior. The atmosphere reflects a sense of unity, progress, and the beginning of a new era.",
    # Yeni olaylar ve promptları ekleyebilirsiniz:
    # "ankara_baskent": "13 Ekim 1923'te Ankara'nın başkent oluşunu anlatan sembolik görsel.",
    # "izmirin_kurtulusu": "9 Eylül 1922'de İzmir'in kurtuluşunu tasvir eden tarihi resim.",
}


@app.route("/generate-image", methods=["POST"])
def generate_image_route():

    data = request.get_json()
    # Frontend'den sadece event_key gelmesini bekliyoruz
    if not data or "event_key" not in data:
        return jsonify({"error": "Missing 'event_key' in JSON body"}), 400

    event_key = data["event_key"]

    # event_key'e karşılık gelen prompt'u bul
    prompt = EVENT_PROMPTS.get(event_key)

    # Eğer anahtar EVENT_PROMPTS sözlüğünde yoksa hata dön
    if prompt is None:
        return jsonify({"error": f"Bilinmeyen olay anahtarı: {event_key}"}), 400

    print(f"Seçilen Olay Anahtarı: {event_key}") # Debug için logla
    print(f"Kullanılan Prompt: {prompt}") # Debug için prompt'u logla


    try:
        # OpenAI client ile prompt'tan görsel oluşturur
        # Hata çözümü: 'gpt-image-1' modeli DALL-E için geçersizdir.
        # Desteklenen modeller: 'dall-e-2' ve 'dall-e-3'
        # Boyutlar modele göre değişir. dall-e-2 için 256x256, 512x512, 1024x1024
        # dall-e-3 için 1024x1024, 1792x1024, 1024x1792
        # Varsayılan olarak dall-e-2 ve 512x512 kullanalım, bu yaygın olarak desteklenir.
        result = client.images.generate(
             model="gpt-image-1", # Model 'dall-e-2' veya 'dall-e-3' olarak düzeltildi
             prompt=prompt,
            #  size="512x512", # Modele uygun bir boyut seçildi
            #  response_format="b64_json", # base64 formatında al
            #  n=1 # 1 görsel
         )

        # result.data[0].b64_json formatında geliyor
        b64_image = result.data[0].b64_json
        img_bytes = base64.b64decode(b64_image)

    except Exception as e:
        print(f"Görsel oluşturma hatası: {e}") # Hata detayını logla
        # Kullanıcıya daha anlaşılır bir hata mesajı dön
        # OpenAI API'sinden gelen hata mesajını kullanıcıya iletmek faydalı olabilir
        error_message_to_user = f"Görsel oluşturulurken bir hata oluştu: {e}"
        if hasattr(e, 'response') and hasattr(e.response, 'json') and 'error' in e.response.json():
             api_error_detail = e.response.json().get('error', {}).get('message', 'Detay bilinmiyor.')
             error_message_to_user = f"API Hatası: {api_error_detail}" # API'den gelen mesajı kullan
             print(f"OpenAI API Detay Hatası: {api_error_detail}")


        return jsonify({"error": error_message_to_user}), 500

    # Başarılı olursa, oluşan PNG'i direkt binary olarak dönüyoruz
    # Frontend bu binary veriyi alıp gösterecek
    return send_file(
        io.BytesIO(img_bytes),
        mimetype="image/png", # PNG formatında dönecek
        download_name=f"{event_key}_{uuid.uuid4()}.png", # Olay anahtarı ile başlayan rastgele isim
        as_attachment=False # Dosya olarak indirmek yerine tarayıcıda göstermesini söyle
    )

# Ana sayfa rotası (index.html'i render edecek)
@app.route("/")
def index():
    return render_template("index.html")

# Statik dosyaları (CSS, JS, resimler) sunmak için ek bir rotaya gerek yok,
# Flask 'static' klasöründekileri otomatik olarak sunar.

if __name__ == "__main__":
    # Debug modu, geliştirme için kullanışlıdır. Canlıya alırken False yapın.
    # Eğer API anahtarı ayarlanmadıysa, debug=True hata detayını görmenizi sağlar.
    app.run(host="0.0.0.0", port=5000, debug=True)