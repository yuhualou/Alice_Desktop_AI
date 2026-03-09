import os
import sys
import threading
import requests
from dotenv import load_dotenv
from flask import Flask, request
from PyQt6.QtWidgets import QApplication, QLabel, QWidget
from PyQt6.QtGui import QPixmap, QMovie
from PyQt6.QtCore import Qt, QObject, pyqtSignal, QSize
import azure.cognitiveservices.speech as speechsdk
from Alice.settings import BASE_DIR

IMAGES_PATH = os.path.join(BASE_DIR, "static", "images")
env_path = os.path.join(BASE_DIR,'.env')
load_dotenv(dotenv_path=env_path)

class ArisSignal(QObject):
    update_request = pyqtSignal(str)


class ArisViews(QWidget):
    def __init__(self):
        super().__init__()
        self.FIXED_SIZE = 124
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(self.FIXED_SIZE, self.FIXED_SIZE)

        self.label = QLabel(self)
        self.label.setFixedSize(self.FIXED_SIZE, self.FIXED_SIZE)

        self.movie = None
        self.is_talking = False

        self.key = os.getenv('SPEECH_KEY')
        self.region = os.getenv('SPEECH_REGION')

        self.speech_config = speechsdk.SpeechConfig(subscription=self.key, region=self.region)
        self.speech_config.speech_recognition_language = "zh-CN"
        self.audio_config = speechsdk.audio.AudioConfig(use_default_microphone=True)
        self.speech_recognizer = speechsdk.SpeechRecognizer(self.speech_config, self.audio_config)

        # 绑定识别完成事件
        self.speech_recognizer.recognized.connect(self._on_recognized)

        # 初始化显示
        self.update_ui("talk_static")
        self.show()

        # 信号连接
        self.signal = ArisSignal()
        self.signal.update_request.connect(self.update_ui)

        # Flask 后台
        self.app = Flask(__name__)
        self.app.add_url_rule('/update_ui', 'update', self.http_update_ui)
        threading.Thread(target=lambda: self.app.run(port=5002, debug=False, use_reloader=False), daemon=True).start()

    def http_update_ui(self):
        style = request.args.get('style', 'talk_static')
        self.signal.update_request.emit(style)
        return "OK"

    def _on_recognized(self, evt):
        if evt.result.reason == speechsdk.ResultReason.RecognizedSpeech:
            print(f"结果: {evt.result.text}")
            reply = requests.post("http://127.0.0.1:8000/aris/", json={"content": evt.result.text})
            data = reply.json()
            print(data.get("message"))

    def update_ui(self, style):
        # 1. 资源切换逻辑
        gif_path = os.path.join(IMAGES_PATH, f"{style}.gif")
        png_path = os.path.join(IMAGES_PATH, f"{style}.png")

        if self.movie:
            self.movie.stop()
            self.movie = None
        self.label.setMovie(None)
        self.label.setPixmap(QPixmap())

        if os.path.exists(gif_path):
            self.movie = QMovie(gif_path)
            self.movie.setScaledSize(QSize(self.FIXED_SIZE, self.FIXED_SIZE))
            self.label.setMovie(self.movie)
            self.movie.start()
        elif os.path.exists(png_path):
            pixmap = QPixmap(png_path)
            scaled_pixmap = pixmap.scaled(self.FIXED_SIZE, self.FIXED_SIZE, Qt.AspectRatioMode.IgnoreAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation)
            self.label.setPixmap(scaled_pixmap)

        # 2. 录音控制逻辑 (核心改动)
        if style == "talk_start":
            # 开启持续录制
            self.speech_recognizer.start_continuous_recognition_async()
            print("start")
        else:
            # 停止录制
            self.speech_recognizer.stop_continuous_recognition_async()
            print("stop")

        print(f"表情已切换: {style}")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.pos()
            self.is_talking = not self.is_talking
            style = "talk_start" if self.is_talking else "talk_static"
            self.update_ui(style)
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_pos)
            event.accept()


if __name__ == "__main__":
    app_gui = QApplication(sys.argv)
    alice_views = ArisViews()
    sys.exit(app_gui.exec())