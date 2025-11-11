# WhisperSummarizer – Real-Time Audio Transcription & Summarization

WhisperSummarizer is a personal project designed to assist a hearing-impaired person (in this case, my grandfather) during family meals.  
It continuously transcribes ambient audio using Whisper, summarizes the content via the OpenAI API, and displays it through a local web interface (Flask).

---

## 🚀 Features

- 🎙️ Continuous audio recording with "sounddevice"
- 🧠 Local transcription using ["whisper.cpp"](https://github.com/ggerganov/whisper.cpp)
- ✍️ Short and global summaries generated with GPT (via OpenAI API)
- 🌐 Simple local web interface (auto-refresh)
- 📁 Automatic log saving in timestamped folders

---

## 🧱 Technologies Used

- Python 3
- Flask (local web server)
- Whisper.cpp (compiled with GPU CUDA/cuBLAS)
- OpenAI GPT (text summarization)
- Threading (to run recording and processing in parallel)

---

## ⚠️ Known Limitations

- Audio quality: the microphone is not directional, which can affect the relevance of summaries; background noise hinders transcription
- No speaker diarization: multi-speaker conversations are poorly interpreted
- Basic summaries: the process is still simple and lacks deep context
- Rudimentary interface, designed for local and immediate use

---

## 🔧 Potential Improvements

- Add voice detection and noise reduction (preprocessing)
- Integrate automatic speaker diarization with [`pyannote-audio`](https://github.com/pyannote/pyannote-audio)
- Improve prompt structure and summarization logic
- Build a more accessible interface (larger text, pause button, export feature)

---

## 🛠️ Installation

1. 📌 Add your OpenAI API key in "app.py":

client = openai.OpenAI(api_key="YOUR_API_KEY_HERE")

2. 📦 Install Python dependencies :

pip install -r requirements.txt


3. 🧠 Compile Whisper.cpp (required) :

Clone and compile whisper.cpp:
git clone https://github.com/ggerganov/whisper.cpp
cd whisper.cpp
# Compilation with cuBLAS (for NVIDIA GPUs)
cmake -B build-cublas -DWHISPER_CUBLAS=on
cmake --build build-cublas --config Release


4. 📍 In "app.py", update the path to the Whisper executable:

whisper_cmd = "C:\\...\\whisper-cli.exe"


5. ▶️ Start the application :

python app.py


6. 🌐 Open your browser at :

http://localhost:5000

---

📂 Output Structure

Summaries are saved in a folder per session :
Résumé_du_YYYY-MM-DD_HH-MM-SS/

Typical content :

log_resumes_latest.txt (most recent summary)

log_resumes_001.txt, etc. (individual summaries)

resume_final.txt (global final summary)

Recorded .wav files

---

📌 Additional Notes

This project was created for learning purposes (Python, APIs, interfaces, automation) with occasional assistance from ChatGPT.

Building it locally (without relying on turnkey cloud solutions) allowed me to understand each technical layer, from sound input to visual output.

---

📜 Licence

This project is shared for educational and personal use only.
Please do not reuse it for commercial purposes or redistribute without permission.
📩 Contact : gautier.belliet@bsb-education.com

---

🙋‍♂️ Author

Gautier Belliet

Curious about automation, data, and how computing can integrate into our daily lives.

LinkedIn : linkedin.com/in/gautierbelliet
Feel free to reach out if you'd like to connect, it would be a pleasure.
