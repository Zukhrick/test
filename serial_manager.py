import serial

class SerialManager:
    def __init__(self, port='COM5', baudrate=9600):
        self.port = port
        self.baudrate = baudrate
        self.ser = None
        self.connect()

    def connect(self):
        try:
            self.ser = serial.Serial(self.port, self.baudrate, timeout=0.1)
            print(f"Подключено к {self.port}")
        except serial.SerialException:
            print(f"Ошибка подключения к {self.port}. Проверь порт!")

    def read_temperature(self):
        if self.ser and self.ser.is_open:
            try:
                line = self.ser.readline().decode('utf-8').strip()
                if line.startswith("T:"):
                    return float(line[2:])
            except Exception:
                pass
        return None

    def send_brightness(self, brightness):
        if self.ser and self.ser.is_open:
            try:
                command = f"B:{int(brightness)}\n"
                self.ser.write(command.encode('utf-8'))
            except Exception as e:
                print("Ошибка отправки:", e)

    def close(self):
        if self.ser and self.ser.is_open:
            self.ser.close()