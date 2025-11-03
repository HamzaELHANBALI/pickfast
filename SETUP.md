# Quick Setup Guide

## Installation Steps

1. **Navigate to the pickfast directory:**
   ```bash
   cd /Users/hamzaelhanbali/Desktop/pickfast
   ```

2. **Create virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   Create a `.env` file in the project root:
   ```bash
   echo "OPENAI_API_KEY=sk-your-key-here" > .env
   ```
   (Replace `sk-your-key-here` with your actual OpenAI API key)

5. **Run the app:**
   ```bash
   streamlit run app.py
   ```

6. **Open in browser:**
   The app will automatically open at `http://localhost:8501`

## First Time Running

- For YouTube videos: The app will fetch transcripts automatically
- For uploaded files: Whisper will be downloaded on first use (this may take a few minutes)
- Analysis results are cached for 24 hours to save API tokens

## Troubleshooting

- **Missing OpenAI API key**: Make sure `.env` file exists with `OPENAI_API_KEY=sk-...`
- **Whisper download slow**: Normal on first run, it downloads the model (~500MB)
- **YouTube transcript errors**: Some videos don't have transcripts enabled

