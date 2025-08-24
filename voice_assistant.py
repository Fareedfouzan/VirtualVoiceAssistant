import os
import certifi
import uuid
from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs
from elevenlabs.conversational_ai.conversation import Conversation
from elevenlabs.conversational_ai.default_audio_interface import DefaultAudioInterface
from elevenlabs.types import ConversationConfig

os.environ.setdefault('SSL_CERT_FILE', certifi.where())
base_dir = os.path.dirname(__file__)
load_dotenv(os.path.join(base_dir, ".env"))

AGENT_ID = os.getenv("AGENT_ID")
API_KEY = os.getenv("API_KEY")
USER_ID = os.getenv("USER_ID") or str(uuid.uuid4())

if not API_KEY or not AGENT_ID:
    raise SystemExit(
        "Missing credentials. Set API_KEY and AGENT_ID (env or .env) and restart.\n"
        "Example (terminal): export API_KEY='...' && export AGENT_ID='...' && python3 voice_assistant.py"
    )

user_name = "Fareed"
schedule = "Meeting with my team at 11 AM, discuss project updates and deadlines."
prompt = f"You are a helpful assistant. Your interlocutor has the following schedule: {schedule}."
first_message = f"Hello {user_name}, how can I help you today?"

conversation_override = {
    "agent": {
        "prompt": {
            "prompt": prompt,
        },
        "first_message": first_message,
    },
}

config = ConversationConfig(
    conversation_config_override=conversation_override,
    extra_body={},
    dynamic_variables={},
    user_id=USER_ID,
)

client = ElevenLabs(api_key=API_KEY)

def print_agent_response(response):
    print(f"Agent: {response}")

def print_interrupted_response(original, corrected):
    print(f"Agent interrupted, truncated response: {corrected}")

def print_user_transcript(transcript):
    print(f"User: {transcript}")

conversation = Conversation(
    client,
    AGENT_ID,
    config=config,
    requires_auth=True,
    audio_interface=DefaultAudioInterface(),
    callback_agent_response=print_agent_response,
    callback_agent_response_correction=print_interrupted_response,
    callback_user_transcript=print_user_transcript,
)

conversation.start_session()

# keep the main thread alive and attempt graceful shutdown on Ctrl-C
import time
try:
    print("Conversation started — press Ctrl-C to stop.")
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Stopping conversation...")
    # call any available shutdown API on the conversation object
    for method in ("stop_session", "end_session", "close", "terminate"):
        fn = getattr(conversation, method, None)
        if callable(fn):
            try:
                fn()
            except Exception:
                pass
