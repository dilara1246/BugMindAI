import json

import requests
from flask import Flask, render_template, request


app = Flask(__name__)

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:3b"pyth


def generate_bug_report(bug_description):
    prompt = f"""
Sen deneyimli bir yazılım test uzmanısın.

Aşağıdaki kullanıcı açıklamasını incele ve profesyonel bir bug raporu oluştur.

Kullanıcı açıklaması:
{bug_description}

Sadece geçerli JSON formatında cevap ver.
Markdown, açıklama veya kod bloğu ekleme.

JSON yapısı kesinlikle şöyle olmalı:

{{
  "title": "Kısa ve açıklayıcı hata başlığı",
  "description": "Hatanın düzenlenmiş açıklaması",
  "severity": "Low, Medium, High veya Critical",
  "priority": "Low, Medium, High veya Urgent",
  "steps": [
    "Birinci adım",
    "İkinci adım",
    "Üçüncü adım",
    "Dördüncü adım"
  ],
  "expected_result": "Beklenen sonuç",
  "actual_result": "Gerçekleşen sonuç",
  "root_cause": "Olası teknik neden",
  "solution": "Çözüm önerisi"
}}

Cevabın Türkçe olsun.
Bilgi eksikse bunun tahmin olduğunu belirt.
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "format": "json"
        },
        timeout=180
    )

    response.raise_for_status()

    result_text = response.json()["response"].strip()

    return json.loads(result_text)


@app.route("/", methods=["GET", "POST"])
def index():
    report = None
    error = None

    if request.method == "POST":
        bug_description = request.form.get(
            "bug_description",
            ""
        ).strip()

        if not bug_description:
            error = "Lütfen bir hata açıklaması yaz."
        else:
            try:
                report = generate_bug_report(bug_description)

            except requests.exceptions.ConnectionError:
                error = (
                    "Ollama bağlantısı kurulamadı. "
                    "Ollama uygulamasının açık olduğundan emin ol."
                )

            except requests.exceptions.Timeout:
                error = (
                    "Yapay zekâ yanıtı uzun sürdü. "
                    "Lütfen tekrar dene."
                )

            except json.JSONDecodeError:
                error = (
                    "Yapay zekâ cevabı rapor formatına "
                    "dönüştürülemedi. Lütfen tekrar dene."
                )

            except Exception as exception:
                print("Ollama hatası:", exception)

                error = (
                    "Yerel yapay zekâ çalışırken bir hata oluştu. "
                    "Terminaldeki hata mesajını kontrol et."
                )

    return render_template(
        "index.html",
        report=report,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)