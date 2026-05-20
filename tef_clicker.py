import time
import os
import ctypes

LOCK_FILE = "C:\\Users\\Dell\\tef_automation.lock"

# Configurações de mapeamento
AUTO_MAPPING = {
    "Pdv Cliente SiTef": "1",
    "PDVCliSiTef": "1",
    "SiTef": "1",
    "PDV CliSiTef": "1",
    "Confirmação": "S",
    "Atenção": "S",
    "Cancelamento": "S",
    "Encerrar": "E"
}

def find_window_by_substring(substring):
    EnumWindows = ctypes.windll.user32.EnumWindows
    EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int))
    GetWindowText = ctypes.windll.user32.GetWindowTextW
    GetWindowTextLength = ctypes.windll.user32.GetWindowTextLengthW
    IsWindowVisible = ctypes.windll.user32.IsWindowVisible
    
    found_hwnd = [None]
    
    def foreach_window(hwnd, lParam):
        if IsWindowVisible(hwnd):
            length = GetWindowTextLength(hwnd)
            buff = ctypes.create_unicode_buffer(length + 1)
            GetWindowText(hwnd, buff, length + 1)
            if substring.lower() in buff.value.lower():
                found_hwnd[0] = hwnd
                return False
        return True
        
    EnumWindows(EnumWindowsProc(foreach_window), 0)
    return found_hwnd[0]

def send_key(hwnd, key):
    try:
        ctypes.windll.user32.ShowWindow(hwnd, 5)
        ctypes.windll.user32.SetForegroundWindow(hwnd)
        time.sleep(1.0)
        
        vk_code = ord(key.upper())
        ctypes.windll.user32.keybd_event(vk_code, 0, 0, 0)
        time.sleep(0.2)
        ctypes.windll.user32.keybd_event(vk_code, 0, 2, 0)
        
        print(f"[{time.strftime('%H:%M:%S')}] Ação executada: Tecla '{key}'.")
        return True
    except Exception as e:
        print(f"Erro ao enviar tecla: {e}")
        return False

def monitor_loop():
    print("--- MONITOR TEF (AGUARDANDO ATIVAÇÃO NO PAINEL) ---")
    
    while True:
        # Só age se o arquivo de trava (LOCK_FILE) existir
        if os.path.exists(LOCK_FILE):
            for title_part, key in AUTO_MAPPING.items():
                target_hwnd = find_window_by_substring(title_part)
                if target_hwnd:
                    print(f"Janela '{title_part}' detectada. Agindo em 2s...")
                    time.sleep(2.0)
                    send_key(target_hwnd, key)
                    time.sleep(1.0) # Pausa após ação
                    break
        
        time.sleep(1.0)

if __name__ == "__main__":
    monitor_loop()
