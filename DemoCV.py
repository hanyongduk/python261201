import base64
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


IMAGE_MIME_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}
MODEL_NAME = "gpt-4.1-mini"


class ImageAnalysisWorker(QThread):
    completed = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, image_path: Path, api_key: str):
        super().__init__()
        self.image_path = image_path
        self.api_key = api_key

    def run(self) -> None:
        try:
            mime_type = IMAGE_MIME_TYPES.get(self.image_path.suffix.lower())
            if mime_type is None:
                raise ValueError("지원하는 이미지 형식은 JPG, PNG, WEBP입니다.")

            image_data = base64.b64encode(self.image_path.read_bytes()).decode("ascii")
            image_url = f"data:{mime_type};base64,{image_data}"

            client = OpenAI(
                api_key=self.api_key,
                timeout=60.0,
                max_retries=0,
            )
            response = client.responses.create(
                model=MODEL_NAME,
                input=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "input_text",
                                "text": (
                                    "이 사진에 무엇이 있는지 한국어로 설명해 주세요. "
                                    "주요 대상, 배경, 눈에 띄는 세부 사항을 설명하고 "
                                    "확실하지 않은 내용은 추측이라고 밝혀 주세요."
                                ),
                            },
                            {"type": "input_image", "image_url": image_url},
                        ],
                    }
                ],
            )
            self.completed.emit(response.output_text)
        except (OpenAIError, OSError, ValueError) as error:
            self.failed.emit(str(error))


class Form(QMainWindow):
    def __init__(self):
        super().__init__()
        self.image_path: Path | None = None
        self.worker: ImageAnalysisWorker | None = None
        load_dotenv(Path(__file__).resolve().with_name(".env"))
        self.setup_ui()

    def setup_ui(self) -> None:
        self.setWindowTitle("사진 내용 분석")
        self.resize(720, 700)

        central_widget = QWidget(self)
        layout = QVBoxLayout(central_widget)

        button_layout = QHBoxLayout()
        self.select_button = QPushButton("사진 선택")
        self.select_button.clicked.connect(self.select_image)
        self.analyze_button = QPushButton("사진 분석")
        self.analyze_button.setEnabled(False)
        self.analyze_button.clicked.connect(self.analyze_image)
        button_layout.addWidget(self.select_button)
        button_layout.addWidget(self.analyze_button)
        layout.addLayout(button_layout)

        self.path_label = QLabel("분석할 사진을 선택하세요.")
        self.path_label.setWordWrap(True)
        layout.addWidget(self.path_label)

        self.preview_label = QLabel("사진 미리보기")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setMinimumSize(480, 300)
        self.preview_label.setStyleSheet(
            "QLabel { background-color: #f2f2f2; border: 1px solid #cccccc; }"
        )
        layout.addWidget(self.preview_label, 1)

        self.result_text = QPlainTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setPlaceholderText("사진 분석 결과가 여기에 표시됩니다.")
        layout.addWidget(self.result_text, 1)

        self.setCentralWidget(central_widget)
        self.statusBar().showMessage(".env 파일에 OPENAI_API_KEY를 설정하세요.")

    def select_image(self) -> None:
        file_name, _ = QFileDialog.getOpenFileName(
            self,
            "분석할 사진 선택",
            "",
            "이미지 파일 (*.jpg *.jpeg *.png *.webp)",
        )
        if not file_name:
            return

        image_path = Path(file_name)
        if image_path.suffix.lower() not in IMAGE_MIME_TYPES:
            QMessageBox.warning(
                self,
                "지원하지 않는 형식",
                "JPG, PNG, WEBP 형식의 사진을 선택하세요.",
            )
            return

        pixmap = QPixmap(str(image_path))
        if pixmap.isNull():
            QMessageBox.warning(self, "사진 오류", "선택한 사진을 열 수 없습니다.")
            return

        self.image_path = image_path
        self.path_label.setText(str(image_path))
        self.preview_label.setPixmap(
            pixmap.scaled(
                self.preview_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        self.analyze_button.setEnabled(True)
        self.result_text.clear()
        self.statusBar().showMessage("사진을 선택했습니다.")

    def analyze_image(self) -> None:
        if self.image_path is None:
            return

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            QMessageBox.warning(
                self,
                "API 키 설정 필요",
                ".env 파일에 OPENAI_API_KEY=발급받은_API_키 형식으로 설정하세요.",
            )
            return

        self.select_button.setEnabled(False)
        self.analyze_button.setEnabled(False)
        self.result_text.setPlainText("사진을 분석하고 있습니다...")
        self.statusBar().showMessage("OpenAI API에 사진을 보내고 있습니다.")

        self.worker = ImageAnalysisWorker(self.image_path, api_key)
        self.worker.completed.connect(self.show_result)
        self.worker.failed.connect(self.show_error)
        self.worker.finished.connect(self.analysis_finished)
        self.worker.start()

    def show_result(self, result: str) -> None:
        self.result_text.setPlainText(result)
        self.statusBar().showMessage("사진 분석이 완료되었습니다.")

    def show_error(self, message: str) -> None:
        self.result_text.clear()
        self.statusBar().showMessage("사진 분석에 실패했습니다.")
        QMessageBox.critical(self, "사진 분석 오류", message)

    def analysis_finished(self) -> None:
        self.select_button.setEnabled(True)
        self.analyze_button.setEnabled(self.image_path is not None)
        if self.worker is not None:
            self.worker.deleteLater()
            self.worker = None


if __name__ == "__main__":
    app = QApplication(sys.argv)
    form = Form()
    form.show()
    sys.exit(app.exec())
