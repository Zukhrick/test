import sys
from PyQt6.QtWidgets import QApplication, QMainWindow
from form import Ui_MainWindow


class MyForm(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #09090b;
                font-family: "Consolas", monospace;
            }

            QLabel {
                color: #7DD3FC;
                font-size: 14px;
                font-weight: bold; 
            }

            #label {
                color: #ffffff;
                font-size: 16px;
                background-color: #18181b;
                border: 1px solid #22d3ee;
                border-radius: 8px;
                padding: 15px;
            }

            QSpinBox {
                background-color: #18181b;
                color: #f472b6;
                border: 1px solid #3f3f46;
                border-radius: 6px;
                padding: 5px 10px;
                font-size: 16px;
            }

            QSpinBox:focus {
                border: 1px solid #f472b6;
            }

            QSpinBox::up-button, QSpinBox::down-button {
                width: 0;
                border: none;
            }

            QSlider::groove:horizontal {
                background: #27272a;
                height: 4px;
                border-radius: 2px;
            }

            QSlider::sub-page:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f472b6, stop:1 #22d3ee);
                border-radius: 2px;
            }

            QSlider::handle:horizontal {
                background: #09090b;
                border: 2px solid #f472b6;
                width: 14px;
                height: 14px;
                margin: -7px 0;
                border-radius: 8px;
            }

            QSlider::handle:horizontal:hover {
                background: #f472b6;
                border: 2px solid #ffffff;
            }
        """)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyForm()
    window.show()
    sys.exit(app.exec())