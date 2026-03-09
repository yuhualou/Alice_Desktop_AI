import os
import html
import requests
from dotenv import load_dotenv

from Alice.settings import BASE_DIR

import azure.cognitiveservices.speech as speechsdk
# 加载环境变量
env_path = os.path.join(BASE_DIR,'.env')
load_dotenv(dotenv_path=env_path)

class AzureTtsClient:
    def __init__(self):
        key = os.getenv('SPEECH_KEY')
        region = os.getenv('SPEECH_REGION')
        self.speech_config = speechsdk.SpeechConfig(subscription=key, region=region)
        self.speech_config.set_speech_synthesis_output_format(
            speechsdk.SpeechSynthesisOutputFormat.Raw48Khz16BitMonoPcm
        )
        self.synthesizer = speechsdk.SpeechSynthesizer(speech_config=self.speech_config)
        print("---------TTS---------")

    def synthesize_to_stream(self, text, style="cheerful"):
        safe_text = html.escape(text)

        ssml = (
            f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" '
            f'xmlns:mstts="http://www.w3.org/2001/mstts" xml:lang="zh-CN">'
            f'<voice name="zh-CN-XiaoyiNeural">'
            f'<mstts:express-as style="{style}" styledegree="1.5">'
            f'<prosody pitch="+5%" rate="-15%">{safe_text}</prosody>'
            f'</mstts:express-as>'
            f'</voice>'
            f'</speak>'
        )
        requests.get(f"http://127.0.0.1:5001/update_ui?style={style}")
        self.synthesizer.speak_ssml_async(ssml).get()
        requests.get("http://127.0.0.1:5001/update_ui?style=general")

tts_client = AzureTtsClient()