import sys
import os
import folium
import requests

from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton,
    QLineEdit, QLabel, QSizePolicy
)
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl

class MapaApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Interface de Mapeamento")
        self.setGeometry(100, 100, 1000, 800)

        layout = QVBoxLayout()
        layout.setSpacing(5)

        self.lat_origem = QLineEdit("-27.6233")
        self.lat_origem.setStyleSheet("border-radius: 10px; padding: 5px;")
        self.lon_origem = QLineEdit("-54.3106")
        self.lon_origem.setStyleSheet("border-radius: 10px; padding: 5px;")

        self.lat_destino = QLineEdit("-27.8700")
        self.lat_destino.setStyleSheet("border-radius: 10px; padding: 5px;")
        self.lon_destino = QLineEdit("-54.4800")
        self.lon_destino.setStyleSheet("border-radius: 10px; padding: 5px;")

        layout.addWidget(QLabel("Latitude Origem (Horizontina):"))
        layout.addWidget(self.lat_origem)
        layout.addWidget(QLabel("Longitude Origem (Horizontina):"))
        layout.addWidget(self.lon_origem)
        layout.addWidget(QLabel("Latitude Destino (Santa Rosa):"))
        layout.addWidget(self.lat_destino)
        layout.addWidget(QLabel("Longitude Destino (Santa Rosa):"))
        layout.addWidget(self.lon_destino)

        self.botao = QPushButton("Gerar Rota")
        self.botao.setStyleSheet("""
            background-color: #3396D3;
            color: white;
            font-weight: bold;
            padding: 5px 10px;
            border-radius: 10px;
            min-width: 100px;
        """)
        
        self.botao.clicked.connect(self.gerar_mapa)
        layout.addWidget(self.botao)

        self.webview = QWebEngineView()
        self.webview.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.webview)

        self.setLayout(layout)

    def gerar_mapa(self):
        try:
            origem = (float(self.lat_origem.text()), float(self.lon_origem.text()))
            destino = (float(self.lat_destino.text()), float(self.lon_destino.text()))
        except ValueError:
            print("Coordenadas inválidas")
            return

        url = f"http://router.project-osrm.org/route/v1/driving/{origem[1]},{origem[0]};{destino[1]},{destino[0]}?overview=full&geometries=geojson"
        res = requests.get(url)

        if res.status_code != 200:
            print("Erro ao buscar rota:", res.status_code)
            return

        coords = res.json()['routes'][0]['geometry']['coordinates']

        rota = [[lat, lon] for lon, lat in coords]

        mapa = folium.Map()

        folium.PolyLine(rota, color="blue", weight=5).add_to(mapa)

        folium.Marker(location=rota[0], popup="Origem (Horizontina)", icon=folium.Icon(color="green")).add_to(mapa)
        folium.Marker(location=rota[-1], popup="Destino (Santa Rosa)", icon=folium.Icon(color="red")).add_to(mapa)

        mapa.fit_bounds(rota)

        mapa_path = os.path.abspath("mapa.html")
        mapa.save(mapa_path)

        self.webview.load(QUrl.fromLocalFile(mapa_path))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    janela = MapaApp()
    janela.show()
    sys.exit(app.exec_())