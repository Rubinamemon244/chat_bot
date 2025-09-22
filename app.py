import os
import json
import chainlit as cl  # type: ignore
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")

if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY environment variable is not set.")

# Configure Gemini
genai.configure(api_key=gemini_api_key)

# Use lightweight free model
model = genai.GenerativeModel("gemini-1.5-flash-latest")

# STEP 01: Chat Start
@cl.on_chat_start
async def start_chat():
    cl.user_session.set("chat_history", [])
    cl.user_session.set("chat", model.start_chat(history=[]))
    await cl.Message(content="🌸 Welcome to Cute Doll Chatbot! How can I help you today?").send()

# STEP 02: Message Handler
@cl.on_message
async def main(message: cl.Message):
    msg = cl.Message(content="Thinking... 💭")
    await msg.send()

    chat = cl.user_session.get("chat")
    history = cl.user_session.get("chat_history") or []

    try:
        response = chat.send_message(message.content)
        reply = response.text

        msg.content = reply
        await msg.update()

        history.append({"role": "user", "content": message.content})
        history.append({"role": "assistant", "content": reply})
        cl.user_session.set("chat_history", history)

        print(f"Assistant: {reply}")

    except Exception as e:
        msg.content = f"❌ Error: {str(e)}"
        await msg.update()
        print(str(e))

# STEP 03: Chat End — Save history to file
@cl.on_chat_end
async def end_chat():
    history = cl.user_session.get("chat_history") or []
    with open("data.json", "w") as f:
        json.dump(history, f, indent=2)
        print("Chat history saved to data.json")

