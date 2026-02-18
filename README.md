<p align="center">
  <img src="https://img.icons8.com/color/96/tractor.png" width="80"/>
</p>

<h1 align="center">🌽 Kakumbi Agri AI — AI-Powered Assistant for Zambian Farmers</h1>

<p align="center">
  Empowering Zambian agriculture with AI | Multilingual Support | Disease Detection | Smart Farming
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-green?style=flat&logo=python"/>
  <img src="https://img.shields.io/badge/Streamlit-%23FF4B4B.svg?&style=flat&logo=streamlit&logoColor=white"/>
  <img src="https://img.shields.io/badge/Groq-Powered-blue"/>
  <img src="https://img.shields.io/badge/Open%20Source-%2312100E.svg?&style=flat&logo=github"/>
  <img src="https://img.shields.io/badge/Made%20for-Zambia-orange"/>
</p>

---

## ✨ Overview

**Kakumbi Agri AI** is an open-source, AI-powered digital assistant tailored for Zambian farmers. With a mission to bridge the tech gap in agriculture, it provides real-time solutions for **crop disease detection**, **multilingual remedies**, **market prices**, **weather updates**, and more — all through an intuitive interface.

Built on the Groq AI platform for fast, efficient AI responses.

---

## 🔥 Features

| Feature | Description |
|--------|-------------|
| 🧠 **Crop Disease Detection** | Upload a photo → AI detects disease → Gives remedies (organic & chemical) |
| 💬 **Multilingual Support** | Converts advice into local languages (English, Bemba, Nyanja) + speaks it aloud via TTS |
| ☁️ **Weather Forecasting** | Accurate weather insights for proactive planning |
| 📊 **Market Prices** | Real-time prices for crops in Zambian markets (Lusaka, Copperbelt, etc.) |
| 🌱 **Crop Recommender** | Suggests crops based on region, season, and soil (Maize, Tobacco, Cotton, etc.) |
| 🧾 **Govt. Programs** | Latest agricultural programs (FISP, CEEC, etc.) |
| 🤖 **AI Chatbot** | Get instant farming advice using Groq-powered chatbot |

---

## 🧠 Tech Stack

- **Frontend**: [Streamlit](https://streamlit.io/)
- **Backend**: FastAPI + Python
- **AI Provider**: [Groq](https://groq.com/) (llama3-70b-8192)
- **APIs**: OpenWeatherMap
- **Tools**: `gTTS`, `Pillow`, `Geopy`, `Requests`, `Pandas`

---

## 📁 Project Structure

```bash
kakumbi-agri-ai/
├── backend/
│   ├── features/           # All logic modules
│   │   ├── disease_detection.py
│   │   ├── chatbot.py
│   │   ├── weather.py
│   │   ├── mandi_prices.py
│   │   └── productivity_booster.py
│   ├── data/               # Zambian data files
│   │   ├── zambian_markets.csv
│   │   └── zambian_programs.json
│   ├── config.py           # Configuration
│   └── main.py             # FastAPI backend
├── app.py                  # Streamlit frontend
├── requirements.txt
├── START_KAKUMBI.bat       # Easy startup script
└── README.md


