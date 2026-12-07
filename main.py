import sys
import sqlite3
import time

from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtCore import QTimer

from form import Ui_MainWindow
from serial_manager import SerialManager


class MyForm(QMainWindow, Ui_MainWindow):
    PROLONGED_THRESHOLD_SEC = 10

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
            #labelStatus {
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
            QSpinBox:focus { border: 1px solid #f472b6; }
            QSpinBox::up-button, QSpinBox::down-button { width: 0; border: none; }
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

        self.conn = sqlite3.connect('data.db')
        self.cursor = self.conn.cursor()

        # Инициализация порта (на скриншоте у тебя COM5)
        self.arduino = SerialManager(port='COM5', baudrate=9600)

        self.spinBoxThreshold.setRange(0, 100)
        self.sliderBrightness.setRange(0, 100)

        self.exceed_start_time = None
        self.current_temp = 0.0
        self.ventilation_on = False
        self.current_brightness = 0
        self.manual_mode = False

        self.spinBoxThreshold.valueChanged.connect(self.on_threshold_changed)
        self.sliderBrightness.valueChanged.connect(self.on_brightness_changed)

        self.load_last_state()

        # Таймер опроса порта (каждые 500 мс)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(500)

        self.tick()

    def tick(self):
        # Читаем температуру с Arduino
        temp = self.arduino.read_temperature()
        if temp is not None:
            self.current_temp = temp
        self.update_status()

    def update_status(self):
        threshold = self.spinBoxThreshold.value()
        temp = self.current_temp
        warning_html = ""

        if self.manual_mode:
            self.exceed_start_time = None
            self.current_brightness = self.sliderBrightness.value()
            self.ventilation_on = self.current_brightness > 0
        else:
            if temp > threshold:
                if self.exceed_start_time is None:
                    self.exceed_start_time = time.time()

                excess = temp - threshold
                intensity = min(100, 30 + excess * 3)
                self.current_brightness = intensity
                self.ventilation_on = True

                self.sliderBrightness.blockSignals(True)
                self.sliderBrightness.setValue(int(intensity))
                self.sliderBrightness.blockSignals(False)

                duration = time.time() - self.exceed_start_time
                if duration >= self.PROLONGED_THRESHOLD_SEC:
                    warning_html = f"<br><span style='color: #f87171;'>⚠ ПРЕВЫШЕНИЕ {int(duration)}с!</span>"
            else:
                self.exceed_start_time = None
                self.ventilation_on = False
                self.current_brightness = 0

                self.sliderBrightness.blockSignals(True)
                self.sliderBrightness.setValue(0)
                self.sliderBrightness.blockSignals(False)

        # Отправляем яркость на Arduino
        self.arduino.send_brightness(self.current_brightness)

        vent_status = "ВКЛ" if self.ventilation_on else "ВЫКЛ"
        mode_text = "Ручной" if self.manual_mode else "Авто"
        status = "🌀 Вентиляция активна" if self.ventilation_on else "✅ Вентиляция остановлена"

        # Красивый вывод в несколько строк
        self.labelStatus.setText(
            f"<b>Режим:</b> {mode_text}<br>"
            f"<b>Статус:</b> {status}<br>"
            f"<b>Температура:</b> {temp:.1f}°C &nbsp;&nbsp;|&nbsp;&nbsp; <b>Порог:</b> {threshold}°C<br>"
            f"<b>Вентиляция:</b> {vent_status} &nbsp;&nbsp;|&nbsp;&nbsp; <b>Яркость LED:</b> {self.current_brightness}%"
            f"{warning_html}"
        )

    def on_threshold_changed(self, value):
        self.manual_mode = False
        self.save_to_db(value, self.sliderBrightness.value())
        self.update_status()

    def on_brightness_changed(self, value):
        self.manual_mode = True
        self.save_to_db(self.spinBoxThreshold.value(), value)
        self.update_status()

    def save_to_db(self, threshold, brightness):
        try:
            self.cursor.execute(
                "INSERT INTO settings (threshold, brightness) VALUES (?, ?)",
                (threshold, brightness)
            )
            self.conn.commit()
        except Exception as e:
            print("Ошибка записи в БД:", e)

    def load_last_state(self):
        try:
            self.cursor.execute(
                "SELECT threshold, brightness FROM settings ORDER BY id DESC LIMIT 1"
            )
            row = self.cursor.fetchone()
            if row:
                self.spinBoxThreshold.blockSignals(True)
                self.sliderBrightness.blockSignals(True)

                self.spinBoxThreshold.setValue(row[0])
                self.sliderBrightness.setValue(row[1])

                self.spinBoxThreshold.blockSignals(False)
                self.sliderBrightness.blockSignals(False)
        except sqlite3.OperationalError:
            pass

    def closeEvent(self, event):
        self.arduino.close()
        self.conn.close()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyForm()
    window.show()
    sys.exit(app.exec())