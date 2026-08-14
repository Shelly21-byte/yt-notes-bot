import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi
from groq import Groq
from dotenv import load_dotenv
import os
import re

# Load environment variables
load_dotenv()

# OpenAI client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Page configuration
st.set_page_config(
    page_title="YT Notes Bot",
    page_icon="📝",
    layout="wide"
)

# Title
st.title("📝 YT Notes Bot")
st.write(
    "Turn any YouTube educational video into structured study notes using AI."
)

st.markdown(
    "🎥 **YouTube Video** → 📄 **Transcript** → 🤖 **AI** → 📝 **Study Notes**"
)

# YouTube URL
youtube_url = st.text_input(
    "Enter YouTube Video URL",
    placeholder="https://www.youtube.com/watch?v=..."
)

# Note style
note_style = st.selectbox(
    "Choose note style",
    [
        "Detailed Study Notes",
        "Short Revision Notes",
        "Interview Preparation Notes"
    ]
)


# Extract YouTube video ID
def extract_video_id(url):

    patterns = [
        r"(?:v=)([a-zA-Z0-9_-]{11})",
        r"(?:youtu\.be/)([a-zA-Z0-9_-]{11})",
        r"(?:youtube\.com/shorts/)([a-zA-Z0-9_-]{11})"
    ]

    for pattern in patterns:
        match = re.search(pattern, url)

        if match:
            return match.group(1)

    return None


# Get transcript
def get_transcript(video_id):

    api = YouTubeTranscriptApi()

    transcript = api.fetch(video_id)

    text = " ".join(
        snippet.text for snippet in transcript
    )

    return text


# Generate AI notes
def generate_notes(transcript, note_style):

    prompt = f"""
You are an expert study-notes generator.

Create {note_style} from the following YouTube transcript.

The notes must:

- Have clear headings
- Use bullet points
- Explain important concepts
- Include important definitions
- Include examples mentioned in the transcript
- Highlight important points
- Be easy for a student to understand
- Be useful for revision
- NOT invent information that is not present in the transcript

At the end include:

## Quick Revision

Give the most important points that the student should remember.

Transcript:

{transcript}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3
    )

    return response.choices[0].message.content


# Generate button
if st.button("🚀 Generate Notes"):

    if not youtube_url:

        st.warning("Please enter a YouTube URL.")

    else:

        video_id = extract_video_id(youtube_url)

        if not video_id:

            st.error("Invalid YouTube URL.")

        else:

            try:

                # Transcript
                with st.spinner("📄 Fetching YouTube transcript..."):

                    transcript = get_transcript(video_id)

                st.success("✅ Transcript fetched successfully!")

                # AI notes
                with st.spinner("🤖 AI is generating your notes..."):

                    notes = generate_notes(
                        transcript,
                        note_style
                    )

                st.success("🎉 Notes generated successfully!")

                st.markdown("---")

                # Display notes
                st.markdown(notes)

                st.markdown("---")

                # Download
                st.download_button(
                    label="⬇️ Download Notes",
                    data=notes,
                    file_name="youtube_notes.md",
                    mime="text/markdown"
                )

            except Exception as e:

                st.error(
                    f"Something went wrong: {str(e)}"
                )