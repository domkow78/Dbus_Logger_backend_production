"""
Konfiguracja aplikacji do logowania komunikacji UART.
"""

import os
import socket


def get_env_bool(name: str, default: bool = False) -> bool:
    """Odczyt bool ze zmiennej środowiskowej."""
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on", "y", "t"}


def get_env_int(name: str, default: int) -> int:
    """Odczyt int ze zmiennej środowiskowej (wspiera np. 0x3C)."""
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return int(raw, 0)
    except ValueError:
        return default


def get_env_float(name: str, default: float) -> float:
    """Odczyt float ze zmiennej środowiskowej."""
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return float(raw)
    except ValueError:
        return default

# Detekcja cykli: CMD + DATA
# START: CMD=1001 (0x1001), DATA=01 00
# END:   CMD=1001 (0x1001), DATA=03 00
CYCLE_CMD = bytes([0x10, 0x01])           # Wspólna komenda ID: 1001
CYCLE_START_DATA = bytes([0x01, 0x00])    # DATA dla START cyklu
CYCLE_END_DATA = bytes([0x03, 0x00])      # DATA dla END cyklu

# ==============================================================================
# STATION IDENTIFICATION
# ==============================================================================

def get_station_id():
    """
    Pobiera ID stanowiska z zmiennej środowiskowej lub używa hostname jako fallback.
    
    Returns:
        str: ID stanowiska
    """
    return os.getenv("STATION_ID", socket.gethostname())


def get_local_ip():
    """
    Pobiera lokalny adres IP maszyny.
    
    Returns:
        str: Adres IP lub '127.0.0.1' jeśli nie można ustalić
    """
    try:
        # Trik: połącz się do zewnętrznego IP (nie wysyła pakietów)
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

# Ścieżki do katalogów
LOGS_DIR = "logs/"
APP_LOG_DIR = "app_logs/"

# Plik persystencji licznika cykli
COUNTER_FILE = "logs/.cycle_counter"

# Timeout przerwania połączenia (sekundy)
INTERRUPTION_TIMEOUT = 5.0

# Mechanizm automatycznego wznawiania połączenia
RECONNECT_ENABLED = True          # Czy włączyć automatyczne wznawianie
RECONNECT_DELAY = 2.0             # Opóźnienie między próbami połączenia (sekundy)
RECONNECT_MAX_ATTEMPTS = 0        # Max liczba prób (0 = nieskończone próby)
RECONNECT_BACKOFF = True          # Czy zwiększać opóźnienie przy kolejnych próbach
RECONNECT_MAX_DELAY = 30.0        # Maksymalne opóźnienie między próbami (sekundy)

# Format timestampu
TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S.%f"  # używamy [:-3] dla milisekund

# Rotacja logów aplikacyjnych (dni)
APP_LOG_RETENTION_DAYS = 30
# Rotacja logów cykli (logs/) (dni)
LOGS_RETENTION_DAYS = 30  # domyślnie 7 dni, zmień wg potrzeb


# ==============================================================================
# KOMENDA WYSYŁANA JEDNORAZOWO PO STARCIE CYKLU
# ==============================================================================
# Jeśli włączone, zaraz po wykryciu startu cyklu (CYCLE_START_DATA) backend
# wysyła dodatkową ramkę UART (ADDR + CMD_H + CMD_L + DATA), tą samą ścieżką
# co POST /uart/send.
POST_CYCLE_START_COMMAND_ENABLED = get_env_bool("POST_CYCLE_START_COMMAND_ENABLED", False)
POST_CYCLE_START_ADDR = get_env_int("POST_CYCLE_START_ADDR", 0)
POST_CYCLE_START_CMD_H = get_env_int("POST_CYCLE_START_CMD_H", 0)
POST_CYCLE_START_CMD_L = get_env_int("POST_CYCLE_START_CMD_L", 0)
POST_CYCLE_START_DATA = []  # lista intów 0-255, np. [0xAA, 0x01]


# ============================================================================
# KONFIGURACJA OLED (SSD1306 128x32, I2C)
# ============================================================================

OLED_ENABLED = get_env_bool("OLED_ENABLED", False)
OLED_I2C_BUS = get_env_int("OLED_I2C_BUS", 1)
OLED_I2C_ADDR = get_env_int("OLED_I2C_ADDR", 0x3C)
OLED_UPDATE_SEC = get_env_float("OLED_UPDATE_SEC", 1.0)
OLED_WIDTH = 128
OLED_HEIGHT = 32

# ==============================================================================
# KONFIGURACJA UART
# ==============================================================================

import platform

def detect_os():
    """
    Wykrywa system operacyjny.
    
    Returns:
        str: 'windows', 'linux', lub 'unknown'
    """
    system = platform.system()
    if system == "Windows":
        return "windows"
    elif system == "Linux":
        return "linux"
    else:
        return "unknown"


# Wykryj system
CURRENT_OS = detect_os()

# Domyślne porty szeregowe dla różnych systemów
DEFAULT_PORTS = {
    'windows': 'COM5',
    'linux': '/dev/serial0',      # Raspberry Pi UART (zgodnie z symlinkiem)
    'unknown': 'COM1'
}

# Domyślny port dla aktualnego systemu
DEFAULT_PORT = DEFAULT_PORTS.get(CURRENT_OS, 'COM1')

# Alternatywne porty (sugestie)
COMMON_PORTS = {
    'windows': ['COM1', 'COM3', 'COM4', 'COM5'],
    'linux': [
        '/dev/ttyUSB0',    # USB-UART adapter
        '/dev/ttyUSB1',
        '/dev/ttyAMA0',    # Raspberry Pi hardware UART
        '/dev/ttyS0',      # Standard serial port
        '/dev/serial0',    # Raspberry Pi symlink
    ],
    'unknown': ['COM1']
}

# Domyślne parametry UART
DEFAULT_BAUDRATE = 9600
DEFAULT_BYTESIZE = 8
DEFAULT_PARITY = 'N'  # 'N'=None, 'E'=Even, 'O'=Odd
DEFAULT_STOPBITS = 1
DEFAULT_TIMEOUT = 1.0  # sekundy

# Popularne baudrate
COMMON_BAUDRATES = [
    9600,
    19200,
    38400,
    57600,
    115200,
    230400,
    460800,
]

# Mapowanie parity dla pyserial
def get_parity_constant(parity_char: str):
    """
    Konwertuje znak parity na stałą pyserial.
    
    Args:
        parity_char: 'N', 'E', lub 'O'
    
    Returns:
        Stała pyserial.PARITY_*
    """
    import serial
    parity_map = {
        'N': serial.PARITY_NONE,
        'E': serial.PARITY_EVEN,
        'O': serial.PARITY_ODD,
        'M': serial.PARITY_MARK,
        'S': serial.PARITY_SPACE,
    }
    return parity_map.get(parity_char.upper(), serial.PARITY_NONE)


# ==============================================================================
# HELPER: Lista dostępnych portów
# ==============================================================================

def list_available_ports():
    """
    Zwraca listę dostępnych portów szeregowych w systemie.
    
    Returns:
        list: Lista nazw portów (np. ['COM3', 'COM5'])
    """
    try:
        import serial.tools.list_ports
        ports = serial.tools.list_ports.comports()
        return [port.device for port in ports]
    except ImportError:
        # Jeśli pyserial nie zainstalowane, zwróć domyślne
        return COMMON_PORTS.get(CURRENT_OS, [])