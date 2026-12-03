import sys
from PyQt6.QtWidgets import QApplication, QDialog
from PyQt6 import uic

form_class = uic.loadUiType("DemoForm.ui")[0]

class DemoForm(QDialog, form_class):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setWindowTitle("Demo Form")
        self.label.setText("첫번째 PyQt화면을 출력!")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    demo_form = DemoForm()
    demo_form.show()
    sys.exit(app.exec())
    

