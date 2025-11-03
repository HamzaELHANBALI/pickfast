# 🛍️ PickFast - Product Review Analyzer

A Streamlit app that analyzes YouTube (or uploaded) product review and comparison videos to extract structured product information.

## 🚀 Quick Start

1. **Create and activate virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment:**
   ```bash
   # Create .env file and add your OpenAI API key
   echo "OPENAI_API_KEY=sk-your-key-here" > .env
   # Or manually create .env file with: OPENAI_API_KEY=sk-your-key-here
   ```

4. **Run the app:**
   ```bash
   streamlit run app.py
   ```

5. **Open your browser:**
   Navigate to `http://localhost:8501`

## 📋 Features

- ✨ Paste any YouTube URL or upload video/audio files
- 📝 Extract transcript automatically (supports French and English)
- 🌍 Automatic language detection: tries French first, falls back to English
- 🤖 Analyze product reviews using GPT-4o-mini
- 📦 Identify all products mentioned
- ✅ Extract pros, cons, specs, and pricing for each product
- 🎯 Get final reviewer conclusion and recommendation
- 💾 **Smart caching**: Videos are cached for 24 hours - reprocessing the same video won't consume OpenAI tokens!

## 🛠️ Project Structure

```
pickfast/
├── app.py                # Main Streamlit app
├── requirements.txt      # Dependencies
├── utils/
│   ├── transcript.py     # YouTube transcript extraction & file upload
│   ├── openai_api.py    # OpenAI API integration for product review analysis
│   └── cache.py         # Output formatting utilities
└── .env                  # Environment variables (OPENAI_API_KEY)
```

## 📦 Dependencies

- `streamlit` - Web app framework
- `openai` - OpenAI API client
- `youtube-transcript-api` - YouTube transcript extraction
- `yt-dlp` - YouTube downloader (for future Whisper fallback)
- `whisper` - Speech-to-text (for uploaded files)
- `python-dotenv` - Environment variable management
- `pydub` - Audio processing

## 💡 What PickFast Does

PickFast analyzes product review and comparison videos to extract:

1. **Products Identified** - All products mentioned in the review
2. **Product Summaries** - What the reviewer says about each product
3. **Pros & Cons** - Advantages and disadvantages for each product
4. **Specifications** - Technical details and specs mentioned
5. **Pricing Information** - Price mentions in the video
6. **Final Conclusion** - Reviewer's recommendation and key takeaways

## 🔐 Environment Variables

### Local Development

Create a `.env` file with:
```
OPENAI_API_KEY=sk-your-key-here
```

Or use Streamlit secrets (create `.streamlit/secrets.toml`):
```toml
OPENAI_API_KEY = "sk-your-key-here"
```

## ☁️ Deploy to Streamlit Cloud

1. **Push your code to GitHub:**
   ```bash
   git push -u origin main
   ```

2. **Deploy on Streamlit Cloud:**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Click "New app"
   - Connect your GitHub account and select this repository
   - Set the main file path: `app.py`
   - Click "Deploy!"

3. **Add your API key securely:**
   - After deployment, click the "⚙️" icon (Settings) in the top right
   - Go to "Secrets" tab
   - Add your API key in this format:
     ```toml
     OPENAI_API_KEY = "sk-your-actual-key-here"
     ```
   - Click "Save"

4. **Redeploy if needed:**
   - The app will automatically redeploy, or you can click "Always rerun" in the menu

The app will automatically use `st.secrets` on Streamlit Cloud (no code changes needed - it's already configured!).

## 📝 Usage

### YouTube Videos
1. Paste a YouTube video URL in the "YouTube URL" tab
2. Click "🚀 Analyze Review"
3. Wait for the analysis to complete
4. Review the extracted product information

### Uploaded Files
1. Go to the "Upload Video/Audio" tab
2. Upload a video or audio file (MP4, MP3, WAV, M4A, AVI, MOV, WebM)
3. The file will be transcribed using Whisper
4. Click "🚀 Analyze Review"
5. Review the extracted product information

## 🎯 Example Output

After analyzing a product review video, PickFast will display:

- **Products Found**: Number of products identified
- **For Each Product**:
  - Product name and summary
  - ✅ Pros (advantages)
  - ❌ Cons (disadvantages)
  - ⚙️ Specifications (if mentioned)
  - 💰 Pricing information (if mentioned)
- **Reviewer Conclusion**:
  - 🏆 Recommendation
  - ⚖️ Verdict
  - 🔑 Key Takeaways

## 🔒 Privacy

- API keys stay secure (stored in environment variables or Streamlit secrets)
- No video data stored permanently
- Cached transcripts and analysis stored locally only
- Cache expires after 24 hours

