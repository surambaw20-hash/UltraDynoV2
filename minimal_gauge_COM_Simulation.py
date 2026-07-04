import sys
import random
import serial
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QLineEdit, 
                             QComboBox, QDialog, QListWidget)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
import pyqtgraph as pg

# --- COLOR PALETTE ---
BG_MAIN = "#12141c"
BG_PANEL = "#1a1d26"
ACCENT_CYAN = "#00f0ff"
ACCENT_GREEN = "#00ff66"
ACCENT_ORANGE = "#ffa500"
ACCENT_RED = "#ff3355"
TEXT_WHITE = "#ffffff"
TEXT_MUTED = "#8a92a6"


class RunSummaryPopup(QDialog):
    """Pop-up window box displaying final peak metrics and the completed run graph."""
    def __init__(self, max_hp, top_speed, max_torque, rpms, hp_data, tq_data, max_rpm, parent=None):
        super().__init__(parent)
        self.setWindowTitle("VTECH GARAGE - RUN PULL SUMMARY COMPLETE")
        self.resize(950, 650)
        self.setStyleSheet(f"background-color: {BG_MAIN}; color: {TEXT_WHITE};")
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        lbl_header = QLabel(f"🏁 DYNO RUN RESULTS SUMMARY (LIMIT: {max_rpm} RPM)")
        lbl_header.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        lbl_header.setStyleSheet(f"color: {ACCENT_CYAN};")
        main_layout.addWidget(lbl_header)
        
        # --- TOP ROW: BIG PEAK METRICS CARDS ---
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(15)
        
        # Max HP Card
        card_hp = QWidget()
        card_hp.setStyleSheet(f"background-color: {BG_PANEL}; border: 1px solid {ACCENT_ORANGE}; border-radius: 6px;")
        ly_hp = QVBoxLayout(card_hp)
        lbl_hp_t = QLabel("MAX POWER")
        lbl_hp_t.setFont(QFont("Arial", 9, QFont.Weight.Bold))
        lbl_hp_t.setStyleSheet(f"color: {ACCENT_ORANGE};")
        val_hp = QLabel(f"{max_hp:.1f}")
        val_hp.setFont(QFont("Impact", 38))
        val_hp.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_hp_u = QLabel("HP")
        lbl_hp_u.setStyleSheet(f"color: {TEXT_MUTED};")
        lbl_hp_u.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ly_hp.addWidget(lbl_hp_t)
        ly_hp.addWidget(val_hp)
        ly_hp.addWidget(lbl_hp_u)
        
        # Top Speed Card
        card_speed = QWidget()
        card_speed.setStyleSheet(f"background-color: {BG_PANEL}; border: 1px solid {ACCENT_GREEN}; border-radius: 6px;")
        ly_sp = QVBoxLayout(card_speed)
        lbl_sp_t = QLabel("TOP SPEED")
        lbl_sp_t.setFont(QFont("Arial", 9, QFont.Weight.Bold))
        lbl_sp_t.setStyleSheet(f"color: {ACCENT_GREEN};")
        val_sp = QLabel(f"{int(top_speed)}")
        val_sp.setFont(QFont("Impact", 38))
        val_sp.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_sp_u = QLabel("KPH")
        lbl_sp_u.setStyleSheet(f"color: {TEXT_MUTED};")
        lbl_sp_u.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ly_sp.addWidget(lbl_sp_t)
        ly_sp.addWidget(val_sp)
        ly_sp.addWidget(lbl_sp_u)

        # Max Torque Card
        card_tq = QWidget()
        card_tq.setStyleSheet(f"background-color: {BG_PANEL}; border: 1px solid {ACCENT_RED}; border-radius: 6px;")
        ly_tq = QVBoxLayout(card_tq)
        lbl_tq_t = QLabel("MAX TORQUE")
        lbl_tq_t.setFont(QFont("Arial", 9, QFont.Weight.Bold))
        lbl_tq_t.setStyleSheet(f"color: {ACCENT_RED};")
        val_tq = QLabel(f"{max_torque:.1f}")
        val_tq.setFont(QFont("Impact", 38))
        val_tq.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_tq_u = QLabel("N.m")
        lbl_tq_u.setStyleSheet(f"color: {TEXT_MUTED};")
        lbl_tq_u.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ly_tq.addWidget(lbl_tq_t)
        ly_tq.addWidget(val_tq)
        ly_tq.addWidget(lbl_tq_u)
        
        metrics_layout.addWidget(card_hp)
        metrics_layout.addWidget(card_speed)
        metrics_layout.addWidget(card_tq)
        main_layout.addLayout(metrics_layout, stretch=1)
        
        # --- MIDDLE AREA: FINAL GRAPH VIEWPORT ---
        graph_wrapper = QWidget()
        graph_wrapper.setStyleSheet(f"background-color: {BG_PANEL}; border-radius: 6px;")
        graph_layout = QVBoxLayout(graph_wrapper)
        
        lbl_g_title = QLabel("Final Run Curve Profile Blueprint")
        lbl_g_title.setFont(QFont("Arial", 9, QFont.Weight.Bold))
        lbl_g_title.setStyleSheet(f"color: {TEXT_MUTED};")
        graph_layout.addWidget(lbl_g_title)
        
        final_plot = pg.PlotWidget()
        final_plot.setBackground(BG_MAIN)
        final_plot.showGrid(x=True, y=True, alpha=0.15)
        final_plot.addLegend(offset=(30, 10))
        
        final_plot.plot(rpms, hp_data, pen=pg.mkPen(color=ACCENT_ORANGE, width=3), name="Completed Run HP")
        final_plot.plot(rpms, tq_data, pen=pg.mkPen(color=ACCENT_RED, width=3), name="Completed Run Torque")
        
        graph_layout.addWidget(final_plot)
        main_layout.addWidget(graph_wrapper, stretch=2)
        
        # --- BOTTOM ROW: ACTION BUTTONS ---
        btn_close = QPushButton("CLOSE SUMMARY & SAVE")
        btn_close.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        btn_close.setStyleSheet(f"background-color: {ACCENT_CYAN}; color: {BG_MAIN}; border: none; padding: 12px; border-radius: 4px; font-weight: bold;")
        btn_close.clicked.connect(self.accept)
        main_layout.addWidget(btn_close)


class DataAnalysisPopup(QDialog):
    """The pop-up window box for Data Analysis historical review."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("VTECH GARAGE - Data Analysis Diagnostic")
        self.resize(1100, 700)
        self.setStyleSheet(f"background-color: {BG_MAIN}; color: {TEXT_WHITE};")
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        sidebar = QWidget()
        sidebar.setFixedWidth(280)
        sidebar.setStyleSheet(f"background-color: {BG_PANEL}; border-radius: 8px;")
        sidebar_layout = QVBoxLayout(sidebar)
        
        lbl_dir = QLabel("RUN HISTORY DIRECTORY")
        lbl_dir.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        lbl_dir.setStyleSheet(f"color: {ACCENT_CYAN};")
        
        self.history_list = QListWidget()
        self.history_list.setStyleSheet(f"""
            QListWidget {{ background-color: {BG_MAIN}; border: 1px solid #2d3240; border-radius: 4px; padding: 5px; }}
            QListWidget::item {{ padding: 8px; color: {TEXT_WHITE}; }}
            QListWidget::item:selected {{ background-color: {ACCENT_CYAN}; color: {BG_MAIN}; font-weight: bold; }}
        """)
        self.history_list.addItem("📁 Run_20260705_033433_VTECH.sdp")
        
        btn_close = QPushButton("CLOSE VIEW")
        btn_close.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        btn_close.setStyleSheet(f"background-color: {ACCENT_RED}; color: white; border: none; padding: 12px; border-radius: 6px;")
        btn_close.clicked.connect(self.close)

        sidebar_layout.addWidget(lbl_dir)
        sidebar_layout.addWidget(self.history_list)
        sidebar_layout.addSpacing(10)
        sidebar_layout.addWidget(btn_close)

        graph_panel = QWidget()
        graph_panel.setStyleSheet(f"background-color: {BG_PANEL}; border-radius: 8px;")
        graph_layout = QVBoxLayout(graph_panel)
        
        self.analysis_plot = pg.PlotWidget()
        self.analysis_plot.setBackground(BG_MAIN)
        self.analysis_plot.showGrid(x=True, y=True, alpha=0.15)
        self.analysis_plot.addLegend(offset=(30, 30))
        
        rpms = [1200, 2000, 3000, 4000, 4500, 5200, 6000, 7000, 7500]
        hp_curve = [15, 45, 95, 155, 195, 225, 230, 190, 100]
        torque_curve = [50, 110, 185, 238, 248, 240, 210, 140, 70]
        
        self.analysis_plot.plot(rpms, hp_curve, pen=pg.mkPen(color=ACCENT_ORANGE, width=3), name="Saved Run HP")
        self.analysis_plot.plot(rpms, torque_curve, pen=pg.mkPen(color=ACCENT_RED, width=3), name="Saved Run Torque")

        graph_layout.addWidget(self.analysis_plot)
        main_layout.addWidget(sidebar)
        main_layout.addWidget(graph_panel)


class UltraDynoFrontend(QMainWindow):



    def __init__(self):
        super().__init__()
        self.setWindowTitle("VTECH GARAGE - ULTRADYNO NEXTGEN FRONTEND")
        self.resize(1400, 850)
        self.setStyleSheet(f"background-color: {BG_MAIN}; color: {TEXT_WHITE};")
        
        # Internal configuration tracking variables
        self.current_rpm = 1000
        self.max_rpm_limit = 7500  # Default backup fallback
        
        self.run_data_rpm = []
        self.run_data_hp = []
        self.run_data_tq = []
        self.run_data_kph = []
        
        self.dyno_timer = QTimer()
        self.dyno_timer.setInterval(30)
        self.dyno_timer.timeout.connect(self.update_dyno_stream)
        
        self.init_ui()

    def create_gauge_card(self, title, color):
        card = QWidget()
        card.setStyleSheet(f"background-color: {BG_PANEL}; border-radius: 6px;")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        
        lbl_title = QLabel(title)
        lbl_title.setFont(QFont("Arial", 9, QFont.Weight.Bold))
        lbl_title.setStyleSheet(f"color: {color};")
        
        val_display = QLabel("0")
        val_display.setFont(QFont("Impact", 42))
        val_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        lbl_unit = QLabel(title.split()[-1].replace("(", "").replace(")", ""))
        lbl_unit.setFont(QFont("Arial", 9))
        lbl_unit.setStyleSheet(f"color: {TEXT_MUTED};")
        lbl_unit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(lbl_title)
        layout.addWidget(val_display)
        layout.addWidget(lbl_unit)
        return card, val_display

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        root_layout = QHBoxLayout(central_widget)
        root_layout.setContentsMargins(10, 10, 10, 10)
        root_layout.setSpacing(10)

        # =====================================================================
        # SIDEBAR CONTROLS (WITH MAX RPM INPUT FEATURE)
        # =====================================================================
        sidebar = QWidget()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet(f"background-color: {BG_PANEL}; border-radius: 6px;")
        sb_layout = QVBoxLayout(sidebar)
        
        lbl_brand = QLabel("VTECH GARAGE")
        lbl_brand.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        lbl_brand.setStyleSheet(f"color: {ACCENT_RED}; margin-bottom: 10px;")
        sb_layout.addWidget(lbl_brand)

        btn_live = QPushButton("🏠 LIVE VIEW")
        btn_live.setStyleSheet(f"background-color: {ACCENT_CYAN}; color: {BG_MAIN}; font-weight: bold; padding: 10px; border-radius: 4px;")
        
        btn_analysis = QPushButton("📊 DATA ANALYSIS")
        btn_analysis.setStyleSheet(f"background-color: #242936; color: {TEXT_WHITE}; font-weight: bold; padding: 10px; border-radius: 4px;")
        btn_analysis.clicked.connect(self.open_data_analysis)
        
        sb_layout.addWidget(btn_live)
        sb_layout.addWidget(btn_analysis)
        sb_layout.addSpacing(15)

        self.btn_start = QPushButton("▶ START RUN PULL")
        self.btn_start.setStyleSheet(f"background-color: {ACCENT_GREEN}; color: {BG_MAIN}; font-weight: bold; padding: 10px; border-radius: 4px;")
        self.btn_start.clicked.connect(self.start_dyno_run)
        
        btn_stop = QPushButton("🛑 STOP AUTOSAVE")
        btn_stop.setStyleSheet(f"background-color: {ACCENT_RED}; color: white; font-weight: bold; padding: 10px; border-radius: 4px;")
        btn_stop.clicked.connect(self.stop_dyno_run)
        
        btn_clear = QPushButton("❌ CLEAR GRAPH")
        btn_clear.setStyleSheet("background-color: #2d3240; color: white; padding: 8px; border-radius: 4px;")
        btn_clear.clicked.connect(self.clear_graph_data)

        sb_layout.addWidget(self.btn_start)
        sb_layout.addWidget(btn_stop)
        sb_layout.addWidget(btn_clear)
        sb_layout.addSpacing(15)

        # DYNAMIC PARAMETERS INPUT CONTROLS
        self.add_input_field(sb_layout, "Inertia Mass (kg):", "150.0")
        self.add_input_field(sb_layout, "Roller Diam. (m):", "0.320")
        self.add_input_field(sb_layout, "Correction Mult:", "1.00")
        
        # New Feature: Customizable Max RPM Input Field Box
        self.txt_max_rpm = self.add_input_field(sb_layout, "Max RPM Limit:", "7500")
        
        lbl_com = QLabel("COM Selector:")
        lbl_com.setStyleSheet(f"color: {TEXT_MUTED};")
        self.combo_com = QComboBox()
        self.combo_com.addItems(["COM1","COM2","COM3 (Default)"])
        self.combo_com.setCurrentIndex(2)
        self.combo_com.setStyleSheet(f"background-color: {BG_MAIN}; color: white; padding: 5px; border: 1px solid #2d3240;")
        sb_layout.addWidget(lbl_com)
        sb_layout.addWidget(self.combo_com)

        lbl_mode = QLabel("Simulation Mode:")
        lbl_mode.setStyleSheet(f"color: {TEXT_MUTED};")
        self.combo_mode = QComboBox()
        self.combo_mode.addItems(["Simulation","Live Serial"])
        self.combo_mode.setCurrentIndex(0)
        self.combo_mode.setStyleSheet(f"background-color: {BG_MAIN}; color: white; padding: 5px; border: 1px solid #2d3240;")
        sb_layout.addWidget(lbl_mode)
        sb_layout.addWidget(self.combo_mode)
        
        sb_layout.addStretch()
        root_layout.addWidget(sidebar)

        # =====================================================================
        # WORKSPACE MATRIX MAIN DISPLAY PANELS
        # =====================================================================
        workspace_layout = QVBoxLayout()
        workspace_layout.setSpacing(10)

        top_gauges_layout = QHBoxLayout()
        top_gauges_layout.setSpacing(10)

        self.pane_engine, self.val_rpm = self.create_gauge_card("ENGINE SPEED", ACCENT_CYAN)
        self.pane_roller, self.val_kph = self.create_gauge_card("ROLLER SPEED", ACCENT_GREEN)
        self.pane_hp, self.val_hp = self.create_gauge_card("HORSEPOWER (HP)", ACCENT_ORANGE)
        self.pane_torque, self.val_tq = self.create_gauge_card("TORQUE (NM)", ACCENT_RED)

        top_gauges_layout.addWidget(self.pane_engine)
        top_gauges_layout.addWidget(self.pane_roller)
        top_gauges_layout.addWidget(self.pane_hp)
        top_gauges_layout.addWidget(self.pane_torque)
        workspace_layout.addLayout(top_gauges_layout, stretch=1)

        # Measurements Spectrum Graph at Bottom
        graph_wrapper = QWidget()
        graph_wrapper.setStyleSheet(f"background-color: {BG_PANEL}; border-radius: 6px;")
        graph_outer_layout = QVBoxLayout(graph_wrapper)
        
        lbl_live_graph = QLabel("Measurements Spectrum")
        lbl_live_graph.setFont(QFont("Arial", 9, QFont.Weight.Bold))
        lbl_live_graph.setStyleSheet(f"color: {TEXT_MUTED};")
        
        self.live_plot = pg.PlotWidget()
        self.live_plot.setBackground(BG_MAIN)
        self.live_plot.showGrid(x=True, y=True, alpha=0.15)
        
        self.live_plot.addLegend(offset=(30, 10))
        self.live_curve_hp = self.live_plot.plot([], [], pen=pg.mkPen(color=ACCENT_ORANGE, width=2.5), name="Live HP")
        self.live_curve_tq = self.live_plot.plot([], [], pen=pg.mkPen(color=ACCENT_RED, width=2.5), name="Live Torque")
        
        graph_outer_layout.addWidget(lbl_live_graph)
        graph_outer_layout.addWidget(self.live_plot)
        
        workspace_layout.addWidget(graph_wrapper, stretch=2)
        root_layout.addLayout(workspace_layout)

    def add_input_field(self, layout, label_text, default_value):
        lbl = QLabel(label_text)
        lbl.setStyleSheet(f"color: {TEXT_MUTED}; margin-top: 4px;")
        txt_input = QLineEdit(default_value)
        txt_input.setStyleSheet("background-color: #12141c; color: white; border: 1px solid #2d3240; border-radius: 4px; padding: 6px; font-weight: bold;")
        layout.addWidget(lbl)
        layout.addWidget(txt_input)
        return txt_input

    def start_dyno_run(self):
        # Read the customized limit right before beginning the pull
        try:
            self.max_rpm_limit = int(self.txt_max_rpm.text())
        except ValueError:
            self.max_rpm_limit = 7500 # Safe fallback parameter if typing is broken
            self.txt_max_rpm.setText("7500")
            
        selected_com=self.combo_com.currentText().split()[0]
        selected_mode=self.combo_mode.currentText()
        print(f"Mode: {selected_mode} | Port: {selected_com}")

        if selected_mode=="Live Serial":
            try:
                self.serial_port=serial.Serial(selected_com,115200,timeout=1)
                print("Connected")
            except Exception as e:
                print(e)

        # Dynamically adjust the graph X-axis bounds to match your input limit clean
        self.live_plot.setXRange(1000, self.max_rpm_limit)
        self.live_plot.setYRange(0, 260)

        self.clear_graph_data()
        self.btn_start.setEnabled(False)
        self.btn_start.setText("RUNNING TO LIMIT...")
        self.dyno_timer.start()

    def stop_dyno_run(self):
        self.dyno_timer.stop()
        self.btn_start.setEnabled(True)
        self.btn_start.setText("▶ START RUN PULL")

    def clear_graph_data(self):
        self.current_rpm = 1000
        self.run_data_rpm.clear()
        self.run_data_hp.clear()
        self.run_data_tq.clear()
        self.run_data_kph.clear()
        self.live_curve_hp.setData([], [])
        self.live_curve_tq.setData([], [])
        self.val_rpm.setText("0")
        self.val_kph.setText("0")
        self.val_hp.setText("0.0")
        self.val_tq.setText("0.0")

    def update_dyno_stream(self):
        """Monitors calculations and auto-stops exactly at your custom Max RPM limit."""
        if self.current_rpm >= self.max_rpm_limit:
            self.stop_dyno_run()
            self.trigger_run_summary_popup()
            return
            
        # Accelerate RPM step increments smoothly
        self.current_rpm += random.randint(120, 180)
        x = min(self.current_rpm, self.max_rpm_limit)
        
        # Math calculation modeling scaling dynamically to maximum target line
        peak_power_zone = self.max_rpm_limit * 0.61  # Calculate peak performance around 60% of max limit
        simulated_torque = 242 * (1 - ((x - peak_power_zone) / (self.max_rpm_limit * 0.5)) ** 2) + random.uniform(-1.5, 1.5)
        simulated_hp = (simulated_torque * x) / 5252
        simulated_kph = (x * 0.026)
        
        self.val_rpm.setText(f"{int(x)}")
        self.val_kph.setText(f"{int(simulated_kph)}")
        self.val_hp.setText(f"{max(0.0, simulated_hp):.1f}")
        self.val_tq.setText(f"{max(0.0, simulated_torque):.1f}")
        
        self.run_data_rpm.append(x)
        self.run_data_hp.append(max(0.0, simulated_hp))
        self.run_data_tq.append(max(0.0, simulated_torque))
        self.run_data_kph.append(simulated_kph)
        
        self.live_curve_hp.setData(self.run_data_rpm, self.run_data_hp)
        self.live_curve_tq.setData(self.run_data_rpm, self.run_data_tq)

    def trigger_run_summary_popup(self):
        if not self.run_data_hp:
            return
            
        peak_hp = max(self.run_data_hp)
        top_speed = max(self.run_data_kph)
        peak_torque = max(self.run_data_tq)
        
        summary_box = RunSummaryPopup(
            max_hp=peak_hp, 
            top_speed=top_speed, 
            max_torque=peak_torque,
            rpms=self.run_data_rpm,
            hp_data=self.run_data_hp,
            tq_data=self.run_data_tq,
            max_rpm=self.max_rpm_limit,
            parent=self
        )
        summary_box.exec()

    def open_data_analysis(self):
        popup = DataAnalysisPopup(self)
        popup.exec()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = UltraDynoFrontend()
    window.show()
    sys.exit(app.exec())