# Project: WhisperSummarizer
# Author: Gautier Belliet
# Created with assistance from ChatGPT for educational purposes


import sounddevice as sd
import scipy.io.wavfile as wav
import subprocess
import openai
import time
import threading
import queue
import datetime
import csv
import os
import socket
from flask import Flask, render_template_string

# OpenAI configuration
client = openai.OpenAI(api_key="YOUR_API_KEY_HERE")

# Parameters
DUREE_BLOC = 30
FREQUENCE = 16000
NB_FICHIERS = 3
MEMOIRE_MAX = 5
MAX_POINTS = 8
q = queue.Queue(maxsize=2)
resume_memoire = []
resume_global_points = []
current_display = ""

# Create a timestamped folder
session_time = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
session_dir = f"Résumé_du_{session_time}"
os.makedirs(session_dir, exist_ok=True)

# Paths
log_txt = os.path.join(session_dir, f"log_resumes_{session_time}.txt")
log_csv = os.path.join(session_dir, f"log_resumes_{session_time}.csv")
final_summary = os.path.join(session_dir, f"resume_final_{session_time}.txt")
latest_display = os.path.join(session_dir, "log_resumes_latest.txt")

# Flask app
app = Flask(__name__)

@app.route('/')
def index():
    try:
        with open(latest_display, "r", encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        content = "Aucun résumé disponible pour le moment."

    html = f"""
    <!doctype html>
    <html><head>
    <title>Résumé du repas</title>
    <meta http-equiv="refresh" content="10">
    <style>
        body {{ font-family: sans-serif; background: #f9f9f9; padding: 40px; }}
        h1 {{ color: #2c3e50; text-align: center; }}
        .status {{ text-align: center; color: green; font-weight: bold; margin-bottom: 20px; }}
        pre {{ background: #fff; padding: 20px; border-radius: 10px; font-size: 1.3em; line-height: 1.6; max-width: 800px; margin: auto; white-space: pre-wrap; }}
    </style>
    </head><body>
    <h1>Résumé en direct du repas 🍽️</h1>
    <div class="status">🟢 En cours d’écoute…</div>
    <pre>{{{{ content }}}}</pre>
    </body></html>
    """
    return render_template_string(html, content=content)

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip

def clean_global_summary(existing_points, short_summary):
    prompt_clean = f"""Voici les bullet points actuels :
{chr(10).join('- ' + p for p in existing_points)}

Voici le dernier résumé de 30 secondes :
{short_summary}

Reformule le dernier résumé de 30 secondes pour en faire une synthèse sous forme de bullet point s'il ajoute de nouvelles informations au regard des bullet points actuels. Par rapport aux bullets point existants, supprime uniquement ceux devenus obsolètes. Ne reformule pas les anciens bullets points, laisse les autres inchangés."""

    cleaned_reply = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "Tu es un assistant factuel. Tu ne fais que nettoyer une liste de points. Tu ne reformules jamais."},
            {"role": "user", "content": prompt_clean}
        ],
        temperature=0.2
    ).choices[0].message.content.strip()

    new_cleaned_points = [line.strip("- ").strip() for line in cleaned_reply.splitlines() if line.strip().startswith("-")]
    return new_cleaned_points

def merge_or_trim_points(points):
    if len(points) <= MAX_POINTS:
        return points
    return points[-MAX_POINTS:]

def record_loop():
    compteur = 0
    while True:
        filename = f"recorded_{compteur}.wav"
        print(f"🎤 Enregistrement {DUREE_BLOC} sec → {filename}")
        audio = sd.rec(int(DUREE_BLOC * FREQUENCE), samplerate=FREQUENCE, channels=1, dtype='int16')
        sd.wait()
        wav.write(filename, FREQUENCE, audio)
        if not q.full():
            q.put(filename)
        else:
            print("⚠ Queue pleine, bloc ignoré.")
        compteur = (compteur + 1) % NB_FICHIERS

def processing_loop():
    global current_display, resume_global_points

    with open(log_txt, "w", encoding="utf-8") as f:
        f.write(f"=== LOG DES RÉSUMÉS ({session_time}) ===\n\n")
    with open(log_csv, "w", newline="", encoding="utf-8") as csvfile:
        csv.writer(csvfile).writerow(["Heure", "Transcription", "Résumé Court", "Résumé Global"])

    try:
        while True:
            filename = q.get()
            print(f"✅ Traitement de : {filename}")

            commande = [
                r"C:\\...\\whisper-cli.exe",					# Modifiez ce chemin selon votre installation de whisper.cpp
                "-m", r"..\\..\\..\\models\\ggml-base.bin",
                "-l", "fr",
                filename
            ]
            process = subprocess.Popen(commande, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            stdout, stderr = process.communicate()
            if process.returncode != 0:
                print("❌ Erreur Whisper :", stderr)
                continue

            transcription = stdout.strip()
            if not transcription.strip():
                print("⚠ Aucune transcription détectée.")
                continue

            prompt_court = f"""Voici une transcription brute d’un extrait de 30 secondes d’un repas de famille. Résume ce qui a été dit en 1 ou 2 phrases **max**, ou dis PAS_ASSEZ_D_INFOS s’il n’y a pas de contenu informatif.
Transcription :
{transcription}"""

            court_reply = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Tu résumes strictement ce qui a été dit, sans extrapolation ni invention."},
                    {"role": "user", "content": prompt_court}
                ],
                temperature=0.2
            ).choices[0].message.content.strip()

            if "PAS_ASSEZ_D_INFOS" in court_reply.upper():
                short_summary = "(En attente de contenu…)"
                print("🔇 Pas assez d’infos, résumé court non mis à jour.")
            else:
                short_summary = court_reply

            if short_summary != "(En attente de contenu…)":
                resume_global_points = clean_global_summary(resume_global_points, short_summary)
                if short_summary not in resume_global_points:
                    resume_global_points.append(short_summary)
                resume_global_points = merge_or_trim_points(resume_global_points)

            bloc_time = datetime.datetime.now().strftime("%H:%M:%S")
            with open(log_txt, "a", encoding="utf-8") as f:
                f.write(f"[{bloc_time}]\nRésumé court : {short_summary}\nRésumé global :\n- " + "\n- ".join(resume_global_points) + "\n\n")
            with open(log_csv, "a", newline="", encoding="utf-8") as csvfile:
                csv.writer(csvfile).writerow([bloc_time, transcription, short_summary, " | ".join(resume_global_points)])
            with open(latest_display, "w", encoding="utf-8") as f:
                f.write(f"Mis à jour à {bloc_time}\n\nRésumé des 30 dernières secondes :\n{short_summary}\n\nRésumé global :\n- " + "\n- ".join(resume_global_points))

            print("✅ Résumés mis à jour.")

    except KeyboardInterrupt:
        print("\n⏹ Arrêt demandé. Création du résumé final...")
        final_text = "\n".join(f"- {point}" for point in resume_global_points)
        with open(final_summary, "w", encoding="utf-8") as f:
            f.write("=== RÉSUMÉ FINAL DU REPAS ===\n\n")
            f.write(final_text)
        print("✅ Résumé final enregistré.")

if __name__ == '__main__':
    ip_local = get_local_ip()
    print(f"🚀 Assistant démarré : http://{ip_local}:5000")
    threading.Thread(target=record_loop, daemon=True).start()
    threading.Thread(target=processing_loop, daemon=True).start()
    app.run(host='0.0.0.0', port=5000)
