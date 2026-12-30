
import os
import time
import uuid
import gradio as gr

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from database import (
    create_database,
    save_message,
    get_history,
    get_all_sessions,
    delete_session
)

# -----------------------------
# 1. Configuration
# -----------------------------

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "GEMINI_API_KEY not found. Please check your .env file."
    )

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"

SYSTEM_INSTRUCTION = """
You are a helpful AI assistant.
Give friendly, simple and accurate answers.
Explain difficult topics step by step.
Remember the conversation context when responding.
"""

# -----------------------------
# 2. Database initialization
# -----------------------------

create_database()


def create_session():
    return str(uuid.uuid4())


# -----------------------------
# 3. Prepare Gemini history
# -----------------------------

def prepare_history(history):

    contents = []

    for role, message in history:

        gemini_role = "model" if role == "assistant" else "user"

        contents.append(
            types.Content(
                role=gemini_role,
                parts=[types.Part(text=message)]
            )
        )

    return contents


# -----------------------------
# 4. Format Gradio history
# -----------------------------

def format_history(history):

    messages = []

    for role, message in history:

        messages.append({
            "role": role,
            "content": message
        })

    return messages


# -----------------------------
# 5. Previous chat choices
# -----------------------------

def get_session_choices():

    sessions = get_all_sessions()

    choices = []

    for session_id, created_at in sessions:

        label = f"Chat {session_id[:8]}"

        choices.append((label, session_id))

    return choices


# -----------------------------
# 6. Generate Gemini response
# -----------------------------

def generate_response(message, session_id):

    if not message or not message.strip():
        return None, False

    history = get_history(session_id)

    contents = prepare_history(history)

    contents.append(
        types.Content(
            role="user",
            parts=[types.Part(text=message)]
        )
    )

    for attempt in range(4):

        try:

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.7
                )
            )

            bot_response = response.text

            if not bot_response:
                raise ValueError("Gemini returned an empty response.")

            # Save messages after successful response
            save_message(session_id, "user", message)
            save_message(session_id, "assistant", bot_response)

            return bot_response, True

        except errors.ServerError as e:

            if getattr(e, "code", None) == 503 and attempt < 3:

                time.sleep(2 ** (attempt + 1))
                continue

            return f"Gemini Server Error: {e}", False

        except Exception as e:

            return f"Error: {e}", False

    return "Gemini is temporarily unavailable. Please try again.", False


# -----------------------------
# 7. Send message
# -----------------------------

def send_message(message, session_id):

    if not message or not message.strip():
        return (
            format_history(get_history(session_id)),
            "",
            gr.update(
                choices=get_session_choices(),
                value=session_id
            )
        )

    bot_response, success = generate_response(
        message,
        session_id
    )

    history = get_history(session_id)

    if success:

        updated_history = format_history(history)

    else:

        updated_history = format_history(history)

        updated_history.append({
            "role": "user",
            "content": message
        })

        updated_history.append({
            "role": "assistant",
            "content": bot_response
        })

    return (
        updated_history,
        "",
        gr.update(
            choices=get_session_choices(),
            value=session_id
        )
    )


# -----------------------------
# 8. New chat
# -----------------------------

def new_chat():

    new_session_id = create_session()

    return (
        new_session_id,
        [],
        gr.update(
            choices=get_session_choices(),
            value=None
        ),
        ""
    )


# -----------------------------
# 9. Open previous chat
# -----------------------------

def open_previous_chat(selected_session):

    if not selected_session:

        return (
            create_session(),
            []
        )

    history = get_history(selected_session)

    return (
        selected_session,
        format_history(history)
    )


# -----------------------------
# 10. Refresh chat history
# -----------------------------

def refresh_history(current_session):

    return gr.update(
        choices=get_session_choices(),
        value=current_session
    )


# -----------------------------
# 11. Delete current chat
# -----------------------------

def delete_current_chat(session_id):

    if session_id:
        delete_session(session_id)

    new_session_id = create_session()

    return (
        new_session_id,
        [],
        gr.update(
            choices=get_session_choices(),
            value=None
        )
    )


# -----------------------------
# 12. Gradio UI
# -----------------------------

with gr.Blocks(
    title="My Gemini AI Chatbot",
    theme=gr.themes.Soft()
) as demo:

    session_id = gr.State(value=create_session())

    gr.Markdown(
        """
        # Gemini AI Chatbot

        Your AI assistant with permanent SQLite chat history.
        """
    )

    with gr.Row():

        # Sidebar
        with gr.Column(scale=1):

            gr.Markdown("### Chat Management")

            new_chat_btn = gr.Button(
                "New Chat",
                variant="primary"
            )

            refresh_btn = gr.Button(
                "Refresh History"
            )

            history_dropdown = gr.Dropdown(
                label="Previous Chats",
                choices=get_session_choices(),
                value=None,
                interactive=True
            )

            delete_btn = gr.Button(
                "Delete Current Chat",
                variant="stop"
            )

            gr.Markdown(
                """
                **Features**

                - Gemini AI
                - Conversation memory
                - SQLite storage
                - Previous chats
                - Delete chat
                """
            )

        # Main chat area
        with gr.Column(scale=4):

            chatbot_ui = gr.Chatbot(
                height=500,
                label="Conversation"
            )

            with gr.Row():

                message = gr.Textbox(
                    placeholder="Type your message here...",
                    show_label=False,
                    scale=5,
                    lines=2
                )

                send_btn = gr.Button(
                    "Send",
                    variant="primary",
                    scale=1
                )

    # -------------------------
    # Event connections
    # -------------------------

    send_btn.click(
        fn=send_message,
        inputs=[message, session_id],
        outputs=[
            chatbot_ui,
            message,
            history_dropdown
        ]
    )

    message.submit(
        fn=send_message,
        inputs=[message, session_id],
        outputs=[
            chatbot_ui,
            message,
            history_dropdown
        ]
    )

    new_chat_btn.click(
        fn=new_chat,
        inputs=[],
        outputs=[
            session_id,
            chatbot_ui,
            history_dropdown,
            message
        ]
    )

    history_dropdown.change(
        fn=open_previous_chat,
        inputs=[history_dropdown],
        outputs=[
            session_id,
            chatbot_ui
        ]
    )

    refresh_btn.click(
        fn=refresh_history,
        inputs=[session_id],
        outputs=[history_dropdown]
    )

    delete_btn.click(
        fn=delete_current_chat,
        inputs=[session_id],
        outputs=[
            session_id,
            chatbot_ui,
            history_dropdown
        ]
    )


# -----------------------------
# 13. Launch application
# -----------------------------

if __name__ == "__main__":

    demo.launch()
