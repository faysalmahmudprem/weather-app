import os
import sys

import requests
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget


class WeatherApp(QWidget):
    API_URL = "https://api.openweathermap.org/data/2.5/weather"

    def __init__(self):
        super().__init__()
        self.city_label = QLabel("Enter city name:", self)
        self.city_input = QLineEdit(self)
        self.get_weather_button = QPushButton("Get Weather", self)
        self.temperature_label = QLabel(self)
        self.emoji_label = QLabel(self)
        self.description_label = QLabel(self)
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Weather App")

        vbox = QVBoxLayout()
        vbox.addWidget(self.city_label)
        vbox.addWidget(self.city_input)
        vbox.addWidget(self.get_weather_button)
        vbox.addWidget(self.temperature_label)
        vbox.addWidget(self.emoji_label)
        vbox.addWidget(self.description_label)

        self.setLayout(vbox)
        self.setFixedSize(400, 600)
        vbox.setSpacing(10)
        vbox.setContentsMargins(20, 20, 20, 20)

        self.city_label.setAlignment(Qt.AlignCenter)
        self.city_input.setAlignment(Qt.AlignCenter)
        self.temperature_label.setAlignment(Qt.AlignCenter)
        self.emoji_label.setAlignment(Qt.AlignCenter)
        self.description_label.setAlignment(Qt.AlignCenter)

        self.city_label.setObjectName("city_label")
        self.city_input.setObjectName("city_input")
        self.get_weather_button.setObjectName("get_weather_button")
        self.temperature_label.setObjectName("temperature_label")
        self.emoji_label.setObjectName("emoji_label")
        self.description_label.setObjectName("description_label")

        self.setStyleSheet(
            """
            QLabel, QPushButton {
                font-family: calibri;
            }
            QLabel#city_label {
                font-size: 40px;
                font-style: italic;
            }
            QLineEdit#city_input {
                font-size: 40px;
            }
            QPushButton#get_weather_button {
                font-size: 30px;
                font-weight: bold;
            }
            QLabel#temperature_label {
                font-size: 75px;
                font-weight: bold;
            }
            QLabel#emoji_label {
                font-size: 100px;
                font-family: segoe UI emoji;
            }
            QLabel#description_label {
                font-size: 50px;
            }
            """
        )

        self.get_weather_button.clicked.connect(self.get_weather)

    def get_weather(self):
        city = self.city_input.text().strip()
        if not city:
            self.display_error("Please enter a city name.")
            return

        # Add your own OpenWeather API key in your environment before running:
        api_key = os.getenv("OPENWEATHER_API_KEY")
        if not api_key:
            self.display_error("Missing API key. Set OPENWEATHER_API_KEY.")
            return

        params = {"q": city, "appid": api_key, "units": "metric"}

        try:
            response = requests.get(self.API_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if str(data.get("cod")) == "200":
                self.display_weather(data)
            else:
                self.display_error("City not found.")

        except requests.exceptions.HTTPError as http_error:
            match response.status_code:
                case 400:
                    self.display_error("Bad request. Please check your input.")
                case 401:
                    self.display_error("Unauthorized. Invalid API key.")
                case 403:
                    self.display_error("Forbidden. Access is denied.")
                case 404:
                    self.display_error("Not found. City not found.")
                case 500:
                    self.display_error("Internal server error. Please try again later.")
                case 502:
                    self.display_error("Bad gateway. Invalid response from server.")
                case 503:
                    self.display_error("Service unavailable. Server is down.")
                case 504:
                    self.display_error("Gateway timeout. No response from server.")
                case _:
                    self.display_error(f"HTTP error occurred. {http_error}")

        except requests.exceptions.ConnectionError:
            self.display_error("Connection error. Check your internet connection.")
        except requests.exceptions.Timeout:
            self.display_error("Timeout error. The request timed out.")
        except requests.exceptions.TooManyRedirects:
            self.display_error("Too many redirects. Check the URL.")
        except requests.exceptions.RequestException as request_error:
            self.display_error(f"Request error. {request_error}")

    def display_error(self, message):
        self.temperature_label.setStyleSheet("font-size: 30px;")
        self.temperature_label.setText(message)
        self.emoji_label.clear()
        self.description_label.clear()

    def display_weather(self, data):
        self.temperature_label.setStyleSheet("font-size: 58px;")
        temperature_c = data["main"]["temp"]
        temperature_f = (temperature_c * 9 / 5) + 32
        weather_id = data["weather"][0]["id"]
        weather_description = data["weather"][0]["description"]

        self.temperature_label.setText(f"{temperature_c:.1f} C / {temperature_f:.1f} F")
        self.emoji_label.setText(self.get_weather_emoji(weather_id))
        self.description_label.setText(weather_description.title())

    @staticmethod
    def get_weather_emoji(weather_id):
        if 200 <= weather_id <= 232:
            return "\u26c8\ufe0f"
        if 300 <= weather_id <= 321:
            return "\U0001f326\ufe0f"
        if 500 <= weather_id <= 531:
            return "\U0001f327\ufe0f"
        if 600 <= weather_id <= 622:
            return "\u2744\ufe0f"
        if 701 <= weather_id <= 741:
            return "\U0001f32b\ufe0f"
        if weather_id == 762:
            return "\U0001f30b"
        if weather_id == 771:
            return "\U0001f343"
        if weather_id == 781:
            return "\U0001f32a\ufe0f"
        if weather_id == 800:
            return "\u2600\ufe0f"
        if 801 <= weather_id <= 804:
            return "\u2601\ufe0f"
        return ""


if __name__ == "__main__":
    app = QApplication(sys.argv)
    weather_app = WeatherApp()
    weather_app.show()
    sys.exit(app.exec_())
