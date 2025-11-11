# WhisperSummarizer – Transcription & Résumé en temps réel

WhisperSummarizer est un projet personnel conçu pour assister une personne malentendante (dans ce cas, mon grand-père) lors de repas de famille.  
Il transcrit en continu l’audio ambiant à l’aide de Whisper, génère des résumés grâce à l’API OpenAI, et affiche le tout via une interface web locale (Flask).

---

## 🚀 Fonctionnalités

- 🎙️ Enregistrement audio en continu avec "sounddevice"
- 🧠 Transcription locale avec ["whisper.cpp"](https://github.com/ggerganov/whisper.cpp)
- ✍️ Résumés courts et globaux générés avec GPT (via OpenAI API)
- 🌐 Interface web simple en local (auto-refresh)
- 📁 Sauvegarde automatique des logs dans des dossiers horodatés

---

## 🧱 Technologies utilisées

- Python 3
- Flask (serveur web local)
- Whisper.cpp (compilé avec GPU CUDA/cuBLAS)
- OpenAI GPT (résumés textuels)
- Threading (pour exécuter l’enregistrement + traitement en parallèle)

---

## ⚠️ Limitations connues

- Qualité audio : le micro n’étant pas directionnel, les résumés peuvent manquer de cohérence, les bruits parasites empêchent la transcription
- Diarisation non intégrée : les échanges à plusieurs voix sont très peu compris
- Résumés perfectibles : traitement encore simple et basé sur peu de contexte
- Interface rudimentaire, pensée pour un usage local et immédiat

---

## 🔧 Pistes d'amélioration

- Intégrer une détection de voix + réduction de bruit (preprocessing)
- Ajouter une **diarisation automatique** avec [`pyannote-audio`](https://github.com/pyannote/pyannote-audio)
- Améliorer les prompts et la logique de résumé
- Créer une interface plus accessible (grands caractères, bouton pause, export)

---

## 🛠️ Installation

1. 📌 Ajoutez votre clé API OpenAI dans "app.py" :

client = openai.OpenAI(api_key="YOUR_API_KEY_HERE")


2. 📦 Installez les dépendances Python :

pip install -r requirements.txt


3. 🧠 Compilez Whisper.cpp (requis)

Clonez et compilez whisper.cpp :
git clone https://github.com/ggerganov/whisper.cpp
cd whisper.cpp
# Compilation avec cuBLAS (pour carte NVIDIA)
cmake -B build-cublas -DWHISPER_CUBLAS=on
cmake --build build-cublas --config Release


4. 📍 Dans "app.py", modifiez la ligne pointant vers l'emplacement d'installation de whisper :

whisper_cmd = "C:\\...\\whisper-cli.exe"


5. ▶️ Lancez l'application :

python app.py


6. 🌐 Ouvrez le navigateur :

http://localhost:5000

---

📂 Structure de sortie

Les résumés sont enregistrés dans un dossier par session :
Résumé_du_YYYY-MM-DD_HH-MM-SS/

Contenu typique :

log_resumes_latest.txt (résumé global actualisé)

log_resumes_001.txt, etc. (résumés unitaires)

resume_final.txt (résumé global complet)

fichiers .wav enregistrés

📌 Notes complémentaires

Ce projet a été réalisé dans un but d'apprentissage technique (Python, API, interface, automatisation) avec l’aide ponctuelle de ChatGPT.

L’approche locale (sans passer par des solutions cloud clé-en-main) m’a permis de maîtriser chaque étape technique, du son à l’interface.

📜 Licence
Ce projet est mis à disposition à des fins pédagogiques et personnelles uniquement.
Veuillez ne pas le réutiliser à des fins commerciales ou le redistribuer sans autorisation.
📩 Contact : gautier.belliet@bsb-education.com

🙋‍♂️ Auteur

Gautier Belliet

Curieux des enjeux liés à l’automatisation, à la donnée et à la manière dont l'informatique peut s'intégrer à notre quotidien. 

Mon profil LinkedIn : linkedin.com/in/gautierbelliet
N'hésitez pas à me contacter si vous souhaitez échanger, ce sera toujours avec plaisir.
