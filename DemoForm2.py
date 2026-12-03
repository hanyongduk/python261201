import sys
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6 import uic

form_class = uic.loadUiType("DemoForm2.ui")[0]

class DemoForm2(QMainWindow, form_class):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setWindowTitle("Demo Form")
        self.label.setText("첫번째 PyQt화면을 출력!")

    def firstClick(self):
        self.label.setText("첫번째 버튼을 클릭했습니다.")
    def secondClick(self):
        self.label.setText("두번째 버튼을 클릭했습니다.")   
    def thirdClick(self):
        self.label.setText("세번째 버튼을 클릭했습니다.")
    

if __name__ == "__main__":
    app = QApplication(sys.argv)
    demo_form = DemoForm2()
    demo_form.show()
    sys.exit(app.exec())
    

