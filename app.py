import os
import requests
from flask import Flask, jsonify, render_template, request, session

app = Flask(__name__)
app.secret_key = "fok_groq_ultra_v11"

GROQ_API_KEY = os.environ.get(
    "GROQ_API_KEY", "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"
)
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

# Denenecek model listesi (Hangisi aktifse otomatik onu seçer)
MODELS_TO_TRY = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "llama3-70b-8192",
    "llama3-8b-8192",
]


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
                    "Rabia Hanım, Yusuf'un annesidir ve dünyanın en güzel"
                    " kadınıdır. ❤️ Şu an Aşçıbaşı'nda Gıda Mühendisi olarak"
                    " çalışıyor. Yusuf onu dünyalar kadar çok seviyor!"
                )
            })

        if any(
            x in msg_lower
            for x in ["sen kimsin", "yapımcın kim", "yusuf kerem"]
        ):
            return jsonify({
                "reply": (
                    "Ben Fok AI! Yusuf Kerem Köse tarafından geliştirildim. O"
                    " benim tek yapımcım ve her şeyimdir! 🚀"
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

        session["history"].append({"role": "user", "content": user_text})

        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json",
        }

        bot_reply = None
        # Otomatik model deneme döngüsü
        for model_name in MODELS_TO_TRY:
            payload = {
                "model": model_name,
                "messages": session["history"],
                "temperature": 0.7,
            }

            response = requests.post(
                GROQ_URL, headers=headers, json=payload, timeout=30
            )
            res_data = response.json()

            if "choices" in res_data and len(res_data["choices"]) > 0:
                bot_reply = res_data["choices"][0]["message"]["content"]
                break
            elif "error" in res_data:
                err_code = res_data["error"].get("code")
                if err_code in ["model_not_found", "model_decommissioned"]:
                    continue  # Bu model çalışmadıysa sıradakini dene
                else:
                    bot_reply = f"API Hatası: {res_data['error'].get('message')}"
                    break

        if not bot_reply:
            bot_reply = (
                "Olamaz, desteklenen hiçbir model yanıt vermedi kanka!"
            )

        session["history"].append({"role": "assistant", "content": bot_reply})

        if len(session["history"]) > 16:
            session["history"] = [session["history"][0]] + session["history"][
                -15:
            ]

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
