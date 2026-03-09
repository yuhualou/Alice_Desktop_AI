import os
import threading
import sys # 确保导入 sys
from PyQt6.QtWidgets import QApplication # 必须引入
from PyQt6.QtWidgets import QLabel, QWidget
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt, QObject, pyqtSignal
from flask import Flask, request

from Alice.settings import BASE_DIR

IMAGES_PATH = os.path.join(BASE_DIR, "static", "images")

import azure.cognitiveservices.speech as speechsdk

class ArisStt:
    def __init__(self):
        self.key = os.getenv('SPEECH_KEY')
        self.region = os.getenv('SPEECH_REGION')

        self.speech_config = speechsdk.SpeechConfig(subscription=self.key, endpoint=self.region)
        self.speech_config.speech_recognition_language = "zh-CN"
        self.audio_config = speechsdk.audio.AudioConfig(use_default_microphone=True)
        self.speech_recognizer = speechsdk.SpeechRecognizer(
            speech_config=self.speech_config,
            audio_config=self.audio_config
        )
    def aris_stt(self):
        result = self.speech_recognizer.recognize_once()
        if result.reason == speechsdk.ResultReason.RecognizedSpeech:
            print("Recognized: {}".format(result.text))
        elif result.reason == speechsdk.ResultReason.NoMatch:
            print("No speech could be recognized: {}".format(result.no_match_details))
        elif result.reason == speechsdk.ResultReason.Canceled:
            cancellation_details = result.cancellation_details
            print("Speech Recognition canceled: {}".format(cancellation_details.reason))
            if cancellation_details.reason == speechsdk.CancellationReason.Error:
                print("Error details: {}".format(cancellation_details.error_details))

class ArisSignal(QObject):
    update_request = pyqtSignal(str)

class ArisViews(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.label = QLabel(self)
        self.last_style = None

        self.update_ui("general")
        self.show()

        self.drag_pos = None

        self.signal = ArisSignal()
        self.signal.update_request.connect(self.update_ui)

        self.app = Flask(__name__)
        self.app.add_url_rule('/update_ui', 'update', self.http_update_ui)
        threading.Thread(target=lambda: self.app.run(port=5001, debug=False, use_reloader=False), daemon=True).start()

    def http_update_ui(self):
        style = request.args.get('style', 'general')
        self.signal.update_request.emit(style)
        return "OK"

    def update_ui(self,style):
        path = os.path.join(IMAGES_PATH, f"{style}.png")
        if os.path.exists(path):
            pixmap = QPixmap(path)
            scaled_pixmap = pixmap.scaledToWidth(500, Qt.TransformationMode.SmoothTransformation)
            self.label.setPixmap(scaled_pixmap)
            self.label.adjustSize()
            self.adjustSize()
            self.last_style = style
            print(f"当前表情: {style}")

    def set_position(self, x, y):
        self.move(x, y)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.pos()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_pos)
            event.accept()


if __name__ == "__main__":
    app_gui = QApplication(sys.argv)
    alice_views = ArisViews()
    sys.exit(app_gui.exec())