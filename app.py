import streamlit as st
from dotenv import load_dotenv
import os

from openai import OpenAI
from ddgs import DDGS

# Load environment variables
load_dotenv()

# Get OpenRouter API Key
openrouter_api_key = os.getenv("OPENROUTER_API_KEY")

# OpenRouter Client
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=openrouter_api_key,
)

# Streamlit Config
st.set_page_config(
    page_title="AI Research Agent",
    page_icon="🤖",
    layout="centered"
)

# App Title
st.title("🤖 AI Research Agent")

st.write("Search the web and get detailed AI-powered research answers.")

# User Input
query = st.text_input("Enter your question:")

# Research Button
if st.button("Research"):

    # Empty Input Check
    if not query.strip():
        st.warning("Please enter a valid question.")

    else:

        with st.spinner("Searching the web and generating answer..."):

            try:

                # DuckDuckGo Search
                with DDGS() as ddgs:
                    results = list(ddgs.text(query, max_results=8))

                # Debug Info
                st.write(f"Search Results Found: {len(results)}")

                # Collect Web Content
                web_content = ""

                for result in results:

                    title = result.get("title", "")
                    body = result.get("body", "")

                    web_content += f"""
                    Title: {title}

                    Content: {body}

                    """

                # Prompt
                prompt = f"""
                You are an expert AI research assistant.

                User Question:
                {query}

                Web Search Information:
                {web_content}

                Instructions:
                - Give a detailed answer
                - Cover multiple important points
                - Use headings and bullet points
                - Explain concepts clearly
                - Include examples where useful
                - Make the answer informative and professional
                - Do not make the answer too short
                """

                # AI Response
                response = client.chat.completions.create(
                    model="google/gemini-2.0-flash-001",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.7,
                    max_tokens=1200
                )

                # Extract Response
                answer = response.choices[0].message.content

                # Show Answer
                st.subheader("📌 AI Answer")
                st.write(answer)

                # Show Sources
                with st.expander("🔍 View Web Sources"):

                    if results:

                        for i, result in enumerate(results, start=1):

                            title = result.get("title", "No Title")
                            link = result.get("href", "No Link")
                            body = result.get("body", "No Description")

                            st.markdown(f"### Source {i}")

                            st.write(f"**Title:** {title}")

                            st.write(f"**Link:** {link}")

                            st.write(body)

                            st.divider()

                    else:
                        st.write("No sources found.")

            except Exception as e:
                st.error(f"Error: {str(e)}")