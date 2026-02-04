import sys
import requests
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QListWidget, QTableWidget, 
                             QTableWidgetItem, QFileDialog, QLabel, QTabWidget, QMessageBox)
from PyQt5.QtCore import Qt
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas

API_BASE = "http://127.0.0.1:8000/api"

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Chemical Equipment Visualizer")
        self.resize(1200, 800)
        self.initUI()
        self.fetch_datasets()

    def initUI(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # Sidebar
        sidebar = QVBoxLayout()
        self.upload_btn = QPushButton("Upload CSV")
        self.upload_btn.clicked.connect(self.upload_file)
        sidebar.addWidget(self.upload_btn)

        sidebar.addWidget(QLabel("Recent Datasets:"))
        self.dataset_list = QListWidget()
        self.dataset_list.itemClicked.connect(self.load_dataset)
        sidebar.addWidget(self.dataset_list)
        
        main_layout.addLayout(sidebar, 1)

        # Main Content
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs, 3)

        # Tab 1: Analysis (Charts)
        self.analysis_tab = QWidget()
        analysis_layout = QVBoxLayout(self.analysis_tab)
        self.figure, self.ax = plt.subplots(figsize=(5, 4))
        self.canvas = FigureCanvas(self.figure)
        analysis_layout.addWidget(self.canvas)
        self.tabs.addTab(self.analysis_tab, "Analysis")

        # Tab 2: Data (Table)
        self.table_tab = QWidget()
        table_layout = QVBoxLayout(self.table_tab)
        self.table = QTableWidget()
        table_layout.addWidget(self.table)
        self.tabs.addTab(self.table_tab, "Data Table")

    def fetch_datasets(self):
        try:
            response = requests.get(f"{API_BASE}/datasets/")
            if response.status_code == 200:
                self.dataset_list.clear()
                datasets = response.json()
                for d in datasets:
                    self.dataset_list.addItem(f"{d['id']} - {d['uploaded_at']}")
                    # Store ID in user role or custom way, but simple parsing is enough for now
        except Exception as e:
            print(f"Error fetching datasets: {e}")

    def upload_file(self):
        fname, _ = QFileDialog.getOpenFileName(self, 'Open CSV', '', 'CSV Files (*.csv)')
        if fname:
            try:
                files = {'file': open(fname, 'rb')}
                response = requests.post(f"{API_BASE}/datasets/", files=files)
                if response.status_code == 201:
                    QMessageBox.information(self, "Success", "File Uploaded Successfully")
                    self.fetch_datasets()
                    data = response.json()
                    self.display_data(data)
                else:
                    QMessageBox.warning(self, "Error", f"Upload Failed: {response.text}")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def load_dataset(self, item):
        # Extract ID from text "ID - Date"
        dataset_id = item.text().split(' - ')[0]
        try:
            response = requests.get(f"{API_BASE}/datasets/{dataset_id}/")
            if response.status_code == 200:
                data = response.json()
                self.display_data(data)
        except Exception as e:
            print(f"Error loading dataset: {e}")

    def display_data(self, data):
        # Populate Table
        equipments = data.get('equipments', [])
        if equipments:
            self.table.setRowCount(len(equipments))
            self.table.setColumnCount(5)
            self.table.setHorizontalHeaderLabels(['Name', 'Type', 'Flowrate', 'Pressure', 'Temperature'])
            
            for i, row in enumerate(equipments):
                self.table.setItem(i, 0, QTableWidgetItem(str(row['name'])))
                self.table.setItem(i, 1, QTableWidgetItem(str(row['type'])))
                self.table.setItem(i, 2, QTableWidgetItem(str(row['flowrate'])))
                self.table.setItem(i, 3, QTableWidgetItem(str(row['pressure'])))
                self.table.setItem(i, 4, QTableWidgetItem(str(row['temperature'])))

        # Populate Charts
        # We need summary stats. If not in main detail, fetch from /stats/ or calculate locally.
        # The view I wrote returns 'summary' key in retrieve.
        summary = data.get('summary')
        if summary:
            self.ax.clear()
            
            # Simple Bar Chart: Avg Flowrate, Pressure, Temp
            categories = ['Flowrate', 'Pressure', 'Temperature']
            values = [summary['avg_flowrate'], summary['avg_pressure'], summary['avg_temperature']]
            
            self.ax.bar(categories, values, color=['red', 'blue', 'orange'])
            self.ax.set_title("Average Parameters")
            self.canvas.draw()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
