
import sys
import requests
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QComboBox, QPushButton, QTextEdit
)
from PyQt5.QtCore import Qt


class CurrencyConverter(QWidget):
    def __init__(self):
        super().__init__()
        self.api_url = "http://127.0.0.1:8000"
        self.init_ui()
        self.load_currencies()
        
    def init_ui(self):
        """Создание интерфейса"""
        self.setWindowTitle(" Конвертер валют")
        self.setFixedSize(420, 380)
        self.setStyleSheet("QWidget { font-size: 13px; }")
        
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(25, 25, 25, 25)
        
        title = QLabel("💱 Конвертер валют")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 5px;")
        layout.addWidget(title)
        
        h1 = QHBoxLayout()
        h1.addWidget(QLabel("Сумма:"))
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("Например: 100")
        h1.addWidget(self.amount_input)
        layout.addLayout(h1)
        
        h2 = QHBoxLayout()
        self.from_combo = QComboBox()
        self.to_combo = QComboBox()
        
        h2.addWidget(QLabel("Из:"))
        h2.addWidget(self.from_combo)
        h2.addWidget(QLabel("В:"))
        h2.addWidget(self.to_combo)
        layout.addLayout(h2)
        
        self.convert_btn = QPushButton(" Конвертировать")
        self.convert_btn.clicked.connect(self.convert_currency)
        self.convert_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50; color: white;
                padding: 10px; font-weight: bold;
                border-radius: 5px; font-size: 14px;
            }
            QPushButton:hover { background-color: #45a049; }
            QPushButton:pressed { background-color: #3d8b40; }
        """)
        layout.addWidget(self.convert_btn)
        
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setPlaceholderText("Результат появится здесь...")
        self.result_text.setStyleSheet("""
            QTextEdit {
                background-color: #f9f9f9; border: 1px solid #ddd;
                border-radius: 5px; padding: 10px;
            }
        """)
        layout.addWidget(self.result_text)
        
        self.setLayout(layout)
        
    def load_currencies(self):
        """Загружает валюты с сервера"""
        try:
            resp = requests.get(f"{self.api_url}/currencies", timeout=3)
            if resp.status_code == 200:
                currencies = resp.json()["currencies"]
                self.from_combo.addItems(currencies)
                self.to_combo.addItems(currencies)
                self.from_combo.setCurrentText("USD")
                self.to_combo.setCurrentText("RUB")
                return
        except:
            pass

        self.from_combo.addItems(SUPPORTED_CURRENCIES)
        self.to_combo.addItems(SUPPORTED_CURRENCIES)
        self.to_combo.setCurrentText("RUB")
        
    def convert_currency(self):
        """Запрос на конвертацию"""
        try:
            amount = float(self.amount_input.text().replace(',', '.'))
            if amount < 0:
                raise ValueError
        except ValueError:
            self.show_error("❌ Введите корректную положительную сумму")
            return
        
        from_curr = self.from_combo.currentText()
        to_curr = self.to_combo.currentText()
        
        self.result_text.setText("⏳ Загрузка...")
        
        try:
            resp = requests.post(
                f"{self.api_url}/convert",
                json={"amount": amount, "from_currency": from_curr, "to_currency": to_curr},
                timeout=5
            )
            
            if resp.status_code == 200:
                data = resp.json()
                self.show_result(
                    f"✅ {data['amount']} {data['from_currency']} = "
                    f"<b>{data['result']} {data['to_currency']}</b>\n\n"
                    f"📊 Курс: 1 {data['from_currency']} = {data['rate']} {data['to_currency']}\n"
                    f"🕐 Курсы актуальны на момент запроса"
                )
            elif resp.status_code == 400:
                self.show_error(f"❌ {resp.json().get('detail', 'Ошибка')}")
            else:
                self.show_error(f"❌ Ошибка сервера: {resp.status_code}")
                
        except requests.exceptions.ConnectionError:
            self.show_error("❌ Нет соединения с сервером.\nЗапустите server.py")
        except Exception as e:
            self.show_error(f"❌ Ошибка: {e}")
    
    def show_result(self, text):
        self.result_text.setStyleSheet("""
            QTextEdit { background-color: #e8f5e9; color: #1b5e20;
                       border: 1px solid #4CAF50; border-radius: 5px; padding: 10px; }
        """)
        self.result_text.setText(text)
        
    def show_error(self, text):
        self.result_text.setStyleSheet("""
            QTextEdit { background-color: #ffebee; color: #b71c1c;
                       border: 1px solid #f44336; border-radius: 5px; padding: 10px; }
        """)
        self.result_text.setText(text)

SUPPORTED_CURRENCIES = ["USD", "EUR", "RUB", "GBP", "JPY", "CNY"]


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = CurrencyConverter()
    window.show()
    sys.exit(app.exec_())