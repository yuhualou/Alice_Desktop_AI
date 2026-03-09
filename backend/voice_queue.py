import queue
import threading

from backend.nlp.nlp_client import nlp_client
from backend.tts.tts_client import tts_client

task_voice_queue = queue.Queue(maxsize=5)

def tts_worker():
    while True:
        text = task_voice_queue.get()
        try:
            nlp_result = nlp_client.get_azure(text)
            tts_client.synthesize_to_stream(text, nlp_result)
        finally:
            task_voice_queue.task_done()

threading.Thread(target=tts_worker, daemon=True).start()