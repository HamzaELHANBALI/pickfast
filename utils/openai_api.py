import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Get API key from Streamlit secrets (for cloud deployment) or environment variable (for local)
def get_openai_api_key():
    """Get OpenAI API key from Streamlit secrets or environment variable."""
    # First try environment variable (works locally with .env file)
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        return api_key
    
    # If not in environment, try Streamlit secrets (works on Streamlit Cloud)
    try:
        import streamlit as st
        return st.secrets["OPENAI_API_KEY"]
    except (KeyError, AttributeError, RuntimeError, ImportError, FileNotFoundError, Exception):
        # If secrets not available, return None (will be caught by caller)
        return None

# Initialize client lazily to avoid issues with st.secrets at module level
def get_openai_client():
    """Get OpenAI client with API key from secrets or environment."""
    api_key = get_openai_api_key()
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found in Streamlit secrets or environment variables. Please set it in .env file (local) or Streamlit Cloud secrets (deployment).")
    return OpenAI(api_key=api_key)


def analyze_product_review(transcript: str):
    """
    Analyze product review/comparison video transcript and extract structured information.
    
    Args:
        transcript: Full transcript text
    
    Returns:
        str: JSON string containing product review analysis
    """
    # Get client (will load API key from secrets or env)
    client = get_openai_client()
    
    # Truncate transcript if too long (to avoid token limits)
    # Keep more context for product reviews - they need more detail
    transcript_snippet = transcript[:15000] if len(transcript) > 15000 else transcript
    
    # --- Product Review Analysis ---
    analysis_prompt = f"""
You are an AI assistant that analyzes product review and comparison videos. Extract structured information about products mentioned in the video.

From this transcript, extract:
1. All products mentioned (with full names/brands)
2. For each product, extract:
   - Summary of what the reviewer says about it
   - Pros (advantages, strengths, positive points)
   - Cons (disadvantages, weaknesses, negative points)
   - Specifications mentioned (if any - dimensions, features, technical details)
   - Pricing information mentioned (if any)
   - Timestamp where the product is discussed (if available)

3. Final conclusion/recommendation from the reviewer:
   - Which product they recommend (if any)
   - Overall verdict
   - Key takeaways

Return JSON in this exact format:
{{
  "products": [
    {{
      "name": "Product Full Name",
      "summary": "Brief summary of what reviewer says about this product",
      "pros": ["pro 1", "pro 2", "pro 3"],
      "cons": ["con 1", "con 2"],
      "specs": ["spec 1", "spec 2"] or [],
      "pricing": "pricing information mentioned" or "",
      "timestamp": "mm:ss" or ""
    }}
  ],
  "conclusion": {{
    "recommendation": "Which product the reviewer recommends (if any)",
    "verdict": "Overall verdict or conclusion",
    "key_takeaways": ["takeaway 1", "takeaway 2", "takeaway 3"]
  }}
}}

IMPORTANT:
- Extract ALL products mentioned, even if briefly discussed
- Be thorough in extracting pros and cons
- If pricing is mentioned, include it
- If specs/technical details are mentioned, include them
- The conclusion should summarize the reviewer's final thoughts and recommendation
- If no clear recommendation is made, state that in the conclusion

Transcript:
{transcript_snippet}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": analysis_prompt}],
        response_format={"type": "json_object"}
    )

    analysis = response.choices[0].message.content
    return analysis

