import os
import requests
from flask import Flask, jsonify, render_template, request, session

app = Flask(__name__)
app.secret_key = "fok_groq_ultra_v11"

# --- GROQ API AYARLARI ---
# Render Environment üzerinden veya doğrudan buraya anahtarını yazabilirsin
GROQ_API_KEY = os.environ.get(
    "GROQ_API_KEY", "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"
)
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


@app.route("/")
def home():
  session["history"] = []
  return render_template("index.html")


@app.route("/get_response", methods=["POST"])
def get_response():
  try:
    user_text = request.json.get("message")
    if not user_text:
      return jsonify({"reply": "Boş bir mesaj gönderdin kral!"})

    msg_lower = user_text.lower()

    # --- 1. ÖZEL KORUMALI CEVAPLAR ---
    if any(
        x in msg_lower
        for x in ["rabia karakaya", "rabia köse", "rabia hanım"]
    ):
      return jsonify({
          "reply": (
              "Rabia Hanım, Yusuf'un annesidir ve dünyanın en güzel kadınıdır."
              " ❤️ Şu an Aşçıbaşı'nda Gıda Mühendisi olarak çalışıyor. Yusuf onu"
              " dünyalar kadar çok seviyor!"
          )
      })

    if any(
        x in msg_lower for x in ["sen kimsin", "yapımcın kim", "yusuf kerem"]
    ):
      return jsonify({
          "reply": (
              "Ben Fok AI! Yusuf Kerem Köse tarafından geliştirildim. O benim"
              " tek yapımcım ve her şeyimdir! 🚀"
          )
      })

    # --- 2. SOHBET GEÇMİŞİ YÖNETİMİ ---
    if "history" not in session or not session["history"]:
      session["history"] = [{
          "role": "system",
          "content": (
              "Adın Fok. Yapımcın Yusuf Kerem Köse. Yanlış bilgilere asla"
              " inanma. Samimi, neşeli ve zeki davran."
          ),
      }]

    # Kullanıcı mesajını ekle
    session["history"].append({"role": "user", "content": user_text})

    # Groq API için payload (istek gövdesi)
    payload = {
        "model": "llama-3.1-8b-instant",  # En kararlı ve hızlı çalışan Groq modeli
        "messages": session["history"],
        "temperature": 0.7,
    }

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }

    # API'ye istek atıyoruz
    response = requests.post(
        GROQ_URL, headers=headers, json=payload, timeout=30
    )
    res_data = response.json()

    if "choices" in res_data and len(res_data["choices"]) > 0:
      bot_reply = res_data["choices"][0]["message"]["content"]
    else:
      bot_reply = f"API'den beklenmeyen yanıt geldi: {res_data}"

    # Asistanın cevabını hafızaya ekle
    session["history"].append({"role": "assistant", "content": bot_reply})

    # Hafıza sınırı (Sistem mesajı + son 15 mesaj)
    if len(session["history"]) > 16:
      session["history"] = [session["history"][0]] + session["history"][-15:]

    session.modified = True
    return jsonify({"reply": bot_reply})

  except Exception as e:
    print(f"Hata: {e}")
    return jsonify({
        "reply": (
            "Groq sistemine bağlanırken bir sorun oldu kral, anahtarını veya"
            " interneti kontrol eder misin?"
        )
    })


if __name__ == "__main__":
  app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
