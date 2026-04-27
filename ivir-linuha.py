# -*- coding: utf-8 -*-
import sys
import os
import hashlib
import time
import json
import requests
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
import platform

def resource_path(relative_path):
    """ Получает абсолютный путь к ресурсам, работает для dev и для PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Определение операционной системы
IS_LINUX = platform.system() == "Linux"

# --- КОНФИГУРАЦИЯ ---
API_KEY = "teest_vash_api_key"  # Замените на ваш реальный API ключ

# Выбор шрифтов в зависимости от ОС
if IS_LINUX:
    MAIN_FONT = "Ubuntu"
    FALLBACK_FONTS = ["Noto Sans", "DejaVu Sans", "Liberation Sans", "sans-serif"]
    SYMBOL_FONT = "Noto Sans Symbols"
def get_available_font():
    """Получить доступный шрифт для системы"""
    families = QFontDatabase.families()
    
    # Пробуем основной шрифт
    if MAIN_FONT in families:
        return MAIN_FONT
    
    # Пробуем запасные варианты
    for font in FALLBACK_FONTS:
        if font in families:
            return font
    
    # Возвращаем системный шрифт по умолчанию
    return QFont().defaultFamily()

LANGUAGES = {
    "RU": {
        "title": "IVIR Безопасность",
        "scan_file": "ФАЙЛ",
        "scan_folder": "ПАПКА",
        "settings": "НАСТРОЙКИ",
        "clear": "ОЧИСТИТЬ",
        "scanned": "Проверено",
        "threats": "Угрозы",
        "status": "Статус",
        "ready": "Готов",
        "scanning": "Сканирование...",
        "results": "РЕЗУЛЬТАТЫ СКАНИРОВАНИЯ",
        "theme": "Тема оформления:",
        "lang_label": "Язык интерфейса:",
        "dark": "Темная (Red Alert)",
        "light": "Светлая (Clean)",
        "back": "◄ НАЗАД",
        "select_file": "Выберите файл для проверки",
        "select_folder": "Выберите папку для проверки",
        "clean": "✓ Чисто",
        "infected": "⚠ Угроза обнаружена",
        "checking": "Проверка",
        "completed": "Завершено"
    },
    "EN": {
        "title": "IVIR Security",
        "scan_file": "FILE",
        "scan_folder": "FOLDER",
        "settings": "SETTINGS",
        "clear": "CLEAR",
        "scanned": "Scanned",
        "threats": "Threats",
        "status": "Status",
        "ready": "Ready",
        "scanning": "Scanning...",
        "results": "SCAN RESULTS",
        "theme": "UI Theme:",
        "lang_label": "Language:",
        "dark": "Dark (Red Alert)",
        "light": "Light (Clean)",
        "back": "◄ BACK",
        "select_file": "Select file to scan",
        "select_folder": "Select folder to scan",
        "clean": "✓ Clean",
        "infected": "⚠ Threat detected",
        "checking": "Checking",
        "completed": "Completed"
    }
}

class ScannerThread(QThread):
    progress = pyqtSignal(str)
    result_signal = pyqtSignal(dict, str)
    status_signal = pyqtSignal(str)
    file_count = pyqtSignal(int)
    threat_found = pyqtSignal(str, dict)
    scan_complete = pyqtSignal()

    def __init__(self, filepath, is_folder=False):
        super().__init__()
        self.filepath = filepath
        self.is_folder = is_folder
        self.scanned_count = 0
        self.threat_count = 0

    def get_file_hash(self, filepath):
        sha256_hash = hashlib.sha256()
        try:
            with open(filepath, "rb") as f:
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            return sha256_hash.hexdigest()
        except Exception as e:
            print(f"Error hashing file {filepath}: {e}")
            return None

    def scan_file(self, filepath):
        """Сканирование одного файла"""
        self.status_signal.emit(f"Checking: {os.path.basename(filepath)}")
        self.progress.emit(f"📄 {os.path.basename(filepath)}")
        
        # Имитация сканирования
        time.sleep(0.5)
        
        file_hash = self.get_file_hash(filepath)
        if file_hash:
            # Здесь можно добавить реальную проверку через API
            result = {"status": "clean", "hash": file_hash}
            self.result_signal.emit(result, filepath)
            return True
        return False

    def run(self):
        try:
            if self.is_folder:
                # Сканирование папки
                files_to_scan = []
                for root, dirs, files in os.walk(self.filepath):
                    for file in files:
                        files_to_scan.append(os.path.join(root, file))
                
                total_files = len(files_to_scan)
                self.file_count.emit(total_files)
                
                for idx, file_path in enumerate(files_to_scan, 1):
                    if self.scan_file(file_path):
                        self.scanned_count += 1
                    self.status_signal.emit(f"Scanning... {idx}/{total_files}")
                    
            else:
                # Сканирование одного файла
                self.file_count.emit(1)
                if self.scan_file(self.filepath):
                    self.scanned_count += 1
            
            self.scan_complete.emit()
            
        except Exception as e:
            self.progress.emit(f"Error: {str(e)}")
            self.scan_complete.emit()

class AnimatedButton(QPushButton):
    """Кнопка с анимацией при наведении"""
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(150)
        self.original_geometry = None
        
    def enterEvent(self, event):
        if self.original_geometry is None:
            self.original_geometry = self.geometry()
        
        new_geo = QRect(
            self.original_geometry.x() - 2,
            self.original_geometry.y() - 2,
            self.original_geometry.width() + 4,
            self.original_geometry.height() + 4
        )
        self.animation.setStartValue(self.geometry())
        self.animation.setEndValue(new_geo)
        self.animation.start()
        super().enterEvent(event)
        
    def leaveEvent(self, event):
        if self.original_geometry:
            self.animation.setStartValue(self.geometry())
            self.animation.setEndValue(self.original_geometry)
            self.animation.start()
        super().leaveEvent(event)

class StatCard(QFrame):
    """Красивая карточка статистики с анимацией"""
    def __init__(self, key, value, color, lang_dict):
        super().__init__()
        self.key = key
        self.color = color
        self.setObjectName("card")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Иконка
        self.icon_label = QLabel()
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Используем разные иконки для разных систем
        if IS_LINUX:
            icon_font = QFont(SYMBOL_FONT, 30)
            icons = {"scanned": "📊", "threats": "⚠", "status": "ℹ"}
        else:
            icon_font = QFont(SYMBOL_FONT, 30)
            icons = {"scanned": "📊", "threats": "⚠", "status": "ℹ"}
        
        self.icon_label.setFont(icon_font)
        self.icon_label.setText(icons.get(key, "●"))
        self.icon_label.setStyleSheet(f"color: {color};")
        
        # Заголовок
        self.title_label = QLabel(lang_dict[key])
        self.title_label.setObjectName("card_title")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Значение
        self.val_label = QLabel(value)
        self.val_label.setObjectName("card_value")
        self.val_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.val_label.setStyleSheet(f"font-size: 36px; font-weight: bold; color: {color};")
        
        layout.addWidget(self.icon_label)
        layout.addWidget(self.title_label)
        layout.addWidget(self.val_label)
        
        # Эффект тени (может работать по-разному на Linux)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 5)
        self.setGraphicsEffect(shadow)

class IvirGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_lang = "RU"
        self.current_theme = "dark"
        self.scanner_thread = None
        self.total_scanned = 0
        self.total_threats = 0
        
        # Установка иконки окна
        icon_path = resource_path("logo.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # Для Linux: попытка установить иконку из стандартных тем
        if IS_LINUX and not os.path.exists(icon_path):
            self.setWindowIcon(QIcon.fromTheme("security-high"))
            
        self.init_ui()
        self.setup_animations()

    def init_ui(self):
        self.setWindowTitle("IVIR Security")
        self.setMinimumSize(1100, 750)
        
        self.central_widget = QStackedWidget()
        self.setCentralWidget(self.central_widget)
        
        self.main_page = QWidget()
        self.settings_page = QWidget()
        
        self.setup_main_page()
        self.setup_settings_page()
        
        self.central_widget.addWidget(self.main_page)
        self.central_widget.addWidget(self.settings_page)
        
        self.apply_styles()

    def setup_main_page(self):
        layout = QVBoxLayout(self.main_page)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(25)

        # Header с градиентом
        header_container = QWidget()
        header_layout = QVBoxLayout(header_container)
        header_layout.setContentsMargins(0, 0, 0, 20)
        
        self.header_label = QLabel("IVIR AV")
        self.header_label.setObjectName("header")
        self.header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        header_layout.addWidget(self.header_label)
        layout.addWidget(header_container)

        # Stats Cards
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(20)
        
        L = LANGUAGES[self.current_lang]
        self.card_scanned = StatCard("scanned", "0", "#4ECDC4", L)
        self.card_threats = StatCard("threats", "0", "#FF6B6B", L)
        self.card_status = StatCard("status", L["ready"], "#95E1D3", L)
        
        stats_layout.addWidget(self.card_scanned)
        stats_layout.addWidget(self.card_threats)
        stats_layout.addWidget(self.card_status)
        layout.addLayout(stats_layout)

        # Buttons
        btn_container = QFrame()
        btn_container.setObjectName("button_container")
        btn_layout = QHBoxLayout(btn_container)
        btn_layout.setSpacing(15)
        btn_layout.setContentsMargins(0, 20, 0, 20)
        
        self.btn_file = AnimatedButton("📄 " + L["scan_file"])
        self.btn_folder = AnimatedButton("📁 " + L["scan_folder"])
        self.btn_settings = AnimatedButton("⚙ " + L["settings"])
        self.btn_clear = AnimatedButton("🗑 " + L["clear"])
        
        self.btn_file.setObjectName("scan_button")
        self.btn_folder.setObjectName("scan_button")
        self.btn_settings.setObjectName("settings_button")
        self.btn_clear.setObjectName("clear_button")
        
        for b in [self.btn_file, self.btn_folder, self.btn_settings, self.btn_clear]:
            btn_layout.addWidget(b)
        
        # Подключение обработчиков
        self.btn_file.clicked.connect(self.scan_file)
        self.btn_folder.clicked.connect(self.scan_folder)
        self.btn_settings.clicked.connect(lambda: self.switch_page(1))
        self.btn_clear.clicked.connect(self.clear_all)
        layout.addWidget(btn_container)

        # Results
        results_container = QFrame()
        results_container.setObjectName("results_container")
        results_layout = QVBoxLayout(results_container)
        
        results_header = QLabel(L["results"])
        results_header.setObjectName("section_header")
        results_layout.addWidget(results_header)
        
        self.results_list = QListWidget()
        self.results_list.setObjectName("results_list")
        results_layout.addWidget(self.results_list)
        
        layout.addWidget(results_container)

    def setup_settings_page(self):
        layout = QVBoxLayout(self.settings_page)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(50, 50, 50, 50)
        
        # Заголовок настроек
        settings_title = QLabel("⚙ " + LANGUAGES[self.current_lang]["settings"])
        settings_title.setObjectName("settings_title")
        settings_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(settings_title)
        layout.addSpacing(30)
        
        form = QFrame()
        form.setObjectName("settings_form")
        form_layout = QVBoxLayout(form)
        form_layout.setSpacing(25)
        form_layout.setContentsMargins(50, 50, 50, 50)
        
        # Тема
        theme_container = QFrame()
        theme_container.setObjectName("setting_item")
        theme_layout = QVBoxLayout(theme_container)
        
        self.lbl_theme = QLabel("🎨 " + LANGUAGES[self.current_lang]["theme"])
        self.lbl_theme.setObjectName("setting_label")
        self.theme_combo = QComboBox()
        self.theme_combo.setObjectName("setting_combo")
        self.theme_combo.addItems([
            LANGUAGES[self.current_lang]["dark"], 
            LANGUAGES[self.current_lang]["light"]
        ])
        self.theme_combo.currentIndexChanged.connect(self.change_theme)
        
        theme_layout.addWidget(self.lbl_theme)
        theme_layout.addWidget(self.theme_combo)

        # Язык
        lang_container = QFrame()
        lang_container.setObjectName("setting_item")
        lang_layout = QVBoxLayout(lang_container)
        
        self.lbl_lang = QLabel("🌐 " + LANGUAGES[self.current_lang]["lang_label"])
        self.lbl_lang.setObjectName("setting_label")
        self.lang_combo = QComboBox()
        self.lang_combo.setObjectName("setting_combo")
        self.lang_combo.addItems(["Русский", "English"])
        self.lang_combo.currentIndexChanged.connect(self.change_lang)
        
        lang_layout.addWidget(self.lbl_lang)
        lang_layout.addWidget(self.lang_combo)

        back_btn = AnimatedButton(LANGUAGES[self.current_lang]["back"])
        back_btn.setObjectName("back_button")
        back_btn.clicked.connect(lambda: self.switch_page(0))

        form_layout.addWidget(theme_container)
        form_layout.addWidget(lang_container)
        form_layout.addSpacing(30)
        form_layout.addWidget(back_btn)
        
        layout.addWidget(form)

    def setup_animations(self):
        """Настройка анимаций переходов"""
        self.fade_animation = QPropertyAnimation(self.central_widget, b"windowOpacity")
        self.fade_animation.setDuration(200)

    def switch_page(self, index):
        """Переход между страницами с анимацией"""
        self.central_widget.setCurrentIndex(index)

    def scan_file(self):
        """Открыть диалог выбора файла и начать сканирование"""
        L = LANGUAGES[self.current_lang]
        
        # Для Linux используем нативный диалог
        options = QFileDialog.Option.DontUseNativeDialog if not IS_LINUX else QFileDialog.Option(0)
        
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            L["select_file"], 
            os.path.expanduser("~"),  # Домашняя директория
            "All Files (*.*)",
            options=options
        )
        
        if file_path:
            self.start_scan(file_path, is_folder=False)

    def scan_folder(self):
        """Открыть диалог выбора папки и начать сканирование"""
        L = LANGUAGES[self.current_lang]
        
        # Для Linux используем нативный диалог
        options = QFileDialog.Option.DontUseNativeDialog if not IS_LINUX else QFileDialog.Option(0)
        
        folder_path = QFileDialog.getExistingDirectory(
            self, 
            L["select_folder"],
            os.path.expanduser("~"),  # Домашняя директория
            options=options
        )
        
        if folder_path:
            self.start_scan(folder_path, is_folder=True)

    def start_scan(self, path, is_folder=False):
        """Запустить поток сканирования"""
        if self.scanner_thread and self.scanner_thread.isRunning():
            return
        
        L = LANGUAGES[self.current_lang]
        self.card_status.val_label.setText(L["scanning"])
        self.disable_scan_buttons(True)
        
        self.scanner_thread = ScannerThread(path, is_folder)
        self.scanner_thread.progress.connect(self.on_progress)
        self.scanner_thread.result_signal.connect(self.on_result)
        self.scanner_thread.status_signal.connect(self.on_status)
        self.scanner_thread.file_count.connect(self.on_file_count)
        self.scanner_thread.scan_complete.connect(self.on_scan_complete)
        self.scanner_thread.start()

    def disable_scan_buttons(self, disabled):
        """Отключить/включить кнопки сканирования"""
        self.btn_file.setEnabled(not disabled)
        self.btn_folder.setEnabled(not disabled)

    def on_progress(self, message):
        """Обработка прогресса сканирования"""
        item = QListWidgetItem(message)
        self.results_list.addItem(item)
        self.results_list.scrollToBottom()

    def on_result(self, result, filepath):
        """Обработка результата сканирования файла"""
        L = LANGUAGES[self.current_lang]
        filename = os.path.basename(filepath)
        
        if result["status"] == "clean":
            status_text = f"{L['clean']} - {filename}"
            item = QListWidgetItem(status_text)
            item.setForeground(QColor("#4ECDC4"))
        else:
            status_text = f"{L['infected']} - {filename}"
            item = QListWidgetItem(status_text)
            item.setForeground(QColor("#FF6B6B"))
            self.total_threats += 1
            self.card_threats.val_label.setText(str(self.total_threats))
        
        self.results_list.addItem(item)
        self.total_scanned += 1
        self.card_scanned.val_label.setText(str(self.total_scanned))

    def on_status(self, status):
        """Обновление статуса"""
        pass

    def on_file_count(self, count):
        """Получение количества файлов для сканирования"""
        pass

    def on_scan_complete(self):
        """Завершение сканирования"""
        L = LANGUAGES[self.current_lang]
        self.card_status.val_label.setText(L["completed"])
        self.disable_scan_buttons(False)
        
        # Вернуть статус "Готов" через 3 секунды
        QTimer.singleShot(3000, lambda: self.card_status.val_label.setText(L["ready"]))

    def apply_styles(self):
        """Применение стилей с учетом особенностей Linux"""
        if self.current_theme == "dark":
            bg = "#0a0404"
            card_bg = "#1a0808"
            text = "#ffffff"
            accent = "#FF3366"
            accent_hover = "#FF5588"
            secondary = "#4ECDC4"
            border = "#FF336622"
        else:
            bg = "#f8f9fa"
            card_bg = "#ffffff"
            text = "#2c3e50"
            accent = "#e74c3c"
            accent_hover = "#c0392b"
            secondary = "#3498db"
            border = "#e74c3c22"

        # Получаем доступный шрифт для системы
        font_family = get_available_font()

        self.setStyleSheet(f"""
            QMainWindow, QWidget {{ 
                background-color: {bg}; 
                color: {text}; 
                font-family: '{font_family}', sans-serif; 
            }}
            
            #header {{ 
                font-size: 62px; 
                font-weight: 900; 
                color: {accent}; 
                letter-spacing: 8px;
                text-transform: uppercase;
            }}
            
            #subtitle {{
                font-size: 16px;
                color: {secondary};
                letter-spacing: 3px;
                margin-top: -10px;
            }}
            
            #card {{ 
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {card_bg}, stop:1 {bg});
                border-radius: 25px; 
                border: 2px solid {border}; 
                padding: 25px;
                min-height: 180px;
            }}
            
            #card:hover {{
                border: 2px solid {accent}44;
                background: {card_bg};
            }}
            
            #card_title {{ 
                font-size: 14px; 
                font-weight: 600; 
                color: {text}; 
                text-transform: uppercase; 
                letter-spacing: 2px;
            }}
            
            #settings_title {{
                font-size: 42px;
                font-weight: 800;
                color: {accent};
                letter-spacing: 3px;
            }}
            
            #settings_form {{ 
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {card_bg}, stop:1 {bg});
                padding: 50px; 
                border-radius: 35px; 
                min-width: 500px; 
                border: 2px solid {border};
            }}
            
            #setting_item {{
                background: transparent;
                padding: 15px;
                border-radius: 15px;
                border: 1px solid {border};
            }}
            
            #setting_label {{
                font-size: 16px;
                font-weight: 600;
                color: {text};
                margin-bottom: 8px;
            }}
            
            #button_container {{
                background: transparent;
                border-radius: 20px;
                padding: 10px;
            }}
            
            QPushButton {{ 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {accent}, stop:1 {accent_hover});
                border-radius: 15px; 
                padding: 16px 24px; 
                font-weight: 700; 
                font-size: 14px;
                color: white; 
                border: none; 
                min-width: 140px;
                letter-spacing: 1px;
            }}
            
            QPushButton:hover {{ 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {accent_hover}, stop:1 {accent});
            }}
            
            QPushButton:pressed {{ 
                background: {accent}; 
                padding: 18px 22px 14px 26px;
            }}
            
            QPushButton:disabled {{
                background: #7f8c8d;
                color: #bdc3c7;
            }}
            
            #scan_button {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {secondary}, stop:1 #5FD4C8);
            }}
            
            #scan_button:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #5FD4C8, stop:1 {secondary});
            }}
            
            #clear_button {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #95a5a6, stop:1 #7f8c8d);
            }}
            
            #back_button {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3498db, stop:1 #2980b9);
                min-width: 200px;
                padding: 18px;
                font-size: 16px;
            }}
            
            #results_container {{
                background: {card_bg};
                border-radius: 25px;
                border: 2px solid {border};
                padding: 20px;
            }}
            
            #section_header {{
                font-size: 18px;
                font-weight: 700;
                color: {accent};
                letter-spacing: 2px;
                margin-bottom: 10px;
            }}
            
            QListWidget {{ 
                background: {bg}; 
                border-radius: 20px; 
                border: 1px solid {border}; 
                padding: 15px; 
                color: {text};
                font-size: 13px;
            }}
            
            QListWidget::item {{
                padding: 12px;
                border-radius: 10px;
                margin: 3px 0;
            }}
            
            QListWidget::item:hover {{
                background: {card_bg};
            }}
            
            QComboBox {{ 
                background: {bg}; 
                border: 2px solid {border}; 
                border-radius: 12px; 
                padding: 12px 15px; 
                color: {text};
                font-size: 14px;
                min-height: 25px;
            }}
            
            QComboBox:hover {{
                border: 2px solid {accent}44;
            }}
            
            QComboBox::drop-down {{
                border: none;
                padding-right: 15px;
            }}
            
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid {accent};
                margin-right: 5px;
            }}
            
            QComboBox QAbstractItemView {{ 
                background-color: {card_bg}; 
                selection-background-color: {accent};
                selection-color: white;
                border: 2px solid {border};
                border-radius: 10px;
                padding: 5px;
            }}
            
            QScrollBar:vertical {{
                background: {bg};
                width: 12px;
                border-radius: 6px;
            }}
            
            QScrollBar::handle:vertical {{
                background: {accent};
                border-radius: 6px;
                min-height: 20px;
            }}
            
            QScrollBar::handle:vertical:hover {{
                background: {accent_hover};
            }}
        """)

    def change_lang(self, index):
        self.current_lang = "RU" if index == 0 else "EN"
        self.refresh_ui_text()

    def change_theme(self, index):
        self.current_theme = "dark" if index == 0 else "light"
        self.apply_styles()

    def refresh_ui_text(self):
        L = LANGUAGES[self.current_lang]
        self.btn_file.setText("📄 " + L["scan_file"])
        self.btn_folder.setText("📁 " + L["scan_folder"])
        self.btn_settings.setText("⚙ " + L["settings"])
        self.btn_clear.setText("🗑 " + L["clear"])
        self.lbl_theme.setText("🎨 " + L["theme"])
        self.lbl_lang.setText("🌐 " + L["lang_label"])
        
        for card in [self.card_scanned, self.card_threats, self.card_status]:
            card.title_label.setText(L[card.key])

    def clear_all(self):
        self.results_list.clear()
        self.total_scanned = 0
        self.total_threats = 0
        self.card_scanned.val_label.setText("0")
        self.card_threats.val_label.setText("0")
        self.card_status.val_label.setText(LANGUAGES[self.current_lang]["ready"])

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Установка шрифта для приложения с учетом ОС
    font_family = get_available_font()
    font = QFont(font_family, 10)
    app.setFont(font)
    
    # Для Linux: установка стиля Fusion для лучшей совместимости
    if IS_LINUX:
        app.setStyle("Fusion")
    
    window = IvirGUI()
    window.show()
    sys.exit(app.exec())