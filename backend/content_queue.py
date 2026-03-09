import queue
import re
import threading
from backend.llm.llm_client import alice
from backend.voice_queue import task_voice_queue

task_content_queue = queue.Queue(maxsize=5)#超过五不搭理

def clean(text):
    prefixes_to_strip = ["alice:", "Alice:", "爱丽丝:", "爱丽丝：", "老师:", "user:"]
    for prefix in prefixes_to_strip:
        if text.lower().startswith(prefix.lower()):
            text = text[len(prefix):].strip()

    text = re.sub(r'（.*?）|\(.*?\)', '', text)

    if "老师" not in text and "爱丽丝" in text and len(text) > 5:
        text = "老师，" + text

    return text.strip()

def aris(content):
    get_stream = alice.get_reply(content)#获取流
    messages = []
    reply = ""
    dictionary = {
        '。', '！', '？', '.', '!', '?', '；', ';', '……', '—'
    }
    print("开始获取流")
    for chunk in get_stream:
        token = chunk['message']['content']

        reply += token
        messages.append(token)

        if token == ':':#理论上不会出现：，出现说明LLM又变成第三人称了
            messages.clear()
            reply = ""

        if token in dictionary:
            temp_reply = "".join(messages).strip()
            temp_reply = clean(temp_reply)

            if temp_reply:
                task_voice_queue.put(temp_reply)

            messages.clear()
def aris_worker():
    while True:
        text = task_content_queue.get()
        try:
            aris(text)
        finally:
            task_content_queue.task_done()
threading.Thread(target=aris_worker, daemon=True).start()