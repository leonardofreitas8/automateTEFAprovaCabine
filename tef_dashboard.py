import tkinter as tk
from tkinter import scrolledtext
import threading
import time
import os
import ctypes

# Caminhos e Constantes
LOCK_AUTO = "C:\\Users\\Dell\\tef_automation.lock"
LOCK_WATCHDOG = "C:\\Users\\Dell\\tef_watchdog.lock"
INI_PATH = r"C:\Client\PDVCliSiTef.ini"
TYPE_FILE = "C:\\Users\\Dell\\tef_type.txt"

CORRECT_CONTENT = r"""[ClientSiTef]
le=\Client\Req
leAux= 
gravaAux= 
nomeAux= 
grava=\Client\Resp
nome=IntPos
ext=001
[Restricoes]
ParametrosAdicionais=
ParametrosAdicionaisConfiguraEx=[VersaoAutomacaoCielo=SEXPR1217]
[SITEF]
Ip=tls-prod.fiservapp.com
Empresa=00001404
Terminal=SW000001
[Geral]
ImpressoraPadrao=
[Pinpad]
Porta=AUTO_USB
"""

# Mapeamento com lógica dinâmica
AUTO_MAPPING = {
    "Pdv Cliente SiTef": "DYNAMIC",
    "PDVCliSiTef": "DYNAMIC",
    "SiTef": "DYNAMIC",
    "PDV CliSiTef": "DYNAMIC",
    "cancelar operação": "S", 
    "13 - Operação cancelada": "S",
    "Confirmação": "S",
    "Atenção": "S",
    "Cancelamento": "S",
    "Encerrar": "E"
}

class TefDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Painel de Controle TEF - Aprova Farma")
        self.root.geometry("600x450")
        self.root.attributes("-topmost", True)

        self.auto_active = os.path.exists(LOCK_AUTO)
        self.watchdog_active = os.path.exists(LOCK_WATCHDOG)
        
        # Controle de Estado da Automação
        self.last_hwnd = None
        self.last_action_time = 0
        self.last_type_time = 0
        self.credit_stage = 0 # 0: Seleção Inicial, 1: Seleção A Vista

        self.setup_ui()
        
        self.stop_threads = False
        threading.Thread(target=self.watchdog_loop, daemon=True).start()
        threading.Thread(target=self.automation_loop, daemon=True).start()

    def setup_ui(self):
        frame_btns = tk.Frame(self.root)
        frame_btns.pack(pady=10)

        self.btn_auto = tk.Button(frame_btns, text="LIGAR AUTOMAÇÃO", width=20, height=2, 
                                 bg="red", fg="white", command=self.toggle_auto)
        self.btn_auto.grid(row=0, column=0, padx=10)
        self.update_auto_btn_style()

        self.btn_watch = tk.Button(frame_btns, text="LIGAR WATCHDOG", width=20, height=2,
                                  bg="red", fg="white", command=self.toggle_watchdog)
        self.btn_watch.grid(row=0, column=1, padx=10)
        self.update_watch_btn_style()

        tk.Label(self.root, text="Logs de Atividade:").pack()
        self.log_area = scrolledtext.ScrolledText(self.root, width=70, height=15, state='disabled', bg="black", fg="lightgreen")
        self.log_area.pack(pady=5, padx=10)

        self.log("Painel Iniciado. Aguardando comandos...")

    def log(self, message):
        timestamp = time.strftime("%H:%M:%S")
        msg = f"[{timestamp}] {message}\n"
        self.log_area.configure(state='normal')
        self.log_area.insert(tk.END, msg)
        self.log_area.see(tk.END)
        self.log_area.configure(state='disabled')

    def toggle_auto(self):
        self.auto_active = not self.auto_active
        if self.auto_active:
            with open(LOCK_AUTO, "w") as f: f.write("ON")
            self.log("AUTOMAÇÃO: ATIVADA")
            self.last_hwnd = None 
        else:
            if os.path.exists(LOCK_AUTO): os.remove(LOCK_AUTO)
            self.log("AUTOMAÇÃO: DESATIVADA")
        self.update_auto_btn_style()

    def toggle_watchdog(self):
        self.watchdog_active = not self.watchdog_active
        if self.watchdog_active:
            with open(LOCK_WATCHDOG, "w") as f: f.write("ON")
            self.log("WATCHDOG: ATIVADO")
        else:
            if os.path.exists(LOCK_WATCHDOG): os.remove(LOCK_WATCHDOG)
            self.log("WATCHDOG: DESATIVADO")
        self.update_watch_btn_style()

    def update_auto_btn_style(self):
        if self.auto_active:
            self.btn_auto.config(text="AUTOMAÇÃO: LIGADA", bg="green")
        else:
            self.btn_auto.config(text="AUTOMAÇÃO: DESLIGADA", bg="red")

    def update_watch_btn_style(self):
        if self.watchdog_active:
            self.btn_watch.config(text="WATCHDOG: LIGADO", bg="green")
        else:
            self.btn_watch.config(text="WATCHDOG: DESLIGADO", bg="red")

    def watchdog_loop(self):
        while not self.stop_threads:
            if self.watchdog_active:
                try:
                    if os.path.exists(INI_PATH):
                        with open(INI_PATH, "r", encoding="ascii", errors="ignore") as f:
                            content = f.read()
                        if "Empresa=INVALIDO" in content or "Ip=0.0.0.0" in content:
                            self.log("WATCHDOG: Reset detectado! Restaurando...")
                            with open(INI_PATH, "w", encoding="ascii") as f:
                                f.write(CORRECT_CONTENT)
                            self.log("WATCHDOG: Configuração restaurada.")
                except Exception as e:
                    self.log(f"Erro Watchdog: {e}")
            time.sleep(2)

    def automation_loop(self):
        while not self.stop_threads:
            if self.auto_active:
                for title_part, key in AUTO_MAPPING.items():
                    target_hwnd = self.find_window(title_part)
                    if target_hwnd:
                        # Detecta Nova Transação pelo arquivo de tipo
                        if os.path.exists(TYPE_FILE):
                            mtime = os.path.getmtime(TYPE_FILE)
                            if mtime > self.last_type_time:
                                self.last_type_time = mtime
                                self.credit_stage = 0
                                self.last_hwnd = None
                                self.log("AUTO: Iniciando processamento de nova transação...")

                        # Anti-repetição básica (3 segundos)
                        current_time = time.time()
                        if target_hwnd == self.last_hwnd and (current_time - self.last_action_time < 3):
                            continue
                            
                        # Lógica Dinâmica para Crédito (2 -> 1)
                        if key == "DYNAMIC":
                            try:
                                with open(TYPE_FILE, "r") as f:
                                    t_type = f.read().strip()
                            except: t_type = "1"

                            if t_type == "2": # CRÉDITO
                                if self.credit_stage == 0:
                                    key = "2"
                                    self.credit_stage = 1
                                    self.log("AUTO: [CRÉDITO] Selecionando Opção 2...")
                                else:
                                    key = "1"
                                    self.credit_stage = 2
                                    self.log("AUTO: [CRÉDITO] Selecionando Opção 1 (A Vista)...")
                            else: # DÉBITO
                                key = "1"
                                self.log("AUTO: [DÉBITO] Selecionando Opção 1...")
                        else:
                            self.log(f"AUTO: Janela '{title_part}' detectada.")

                        time.sleep(2.0)
                        
                        if self.auto_active: 
                            if self.send_key_to_win(target_hwnd, key):
                                self.last_hwnd = target_hwnd
                                self.last_action_time = time.time()
                            time.sleep(1.0)
                        break
            time.sleep(1)

    def find_window(self, substring):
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

    def send_key_to_win(self, hwnd, key):
        try:
            ctypes.windll.user32.ShowWindow(hwnd, 5) 
            ctypes.windll.user32.SetForegroundWindow(hwnd)
            ctypes.windll.user32.BringWindowToTop(hwnd)
            time.sleep(1.5) 
            
            vk_code = ord(key.upper())
            
            # Envia via PostMessage
            WM_CHAR = 0x0102
            ctypes.windll.user32.PostMessageW(hwnd, WM_CHAR, vk_code, 0)
            time.sleep(0.5)

            # Envia via keybd_event
            ctypes.windll.user32.keybd_event(vk_code, 0, 0, 0)
            time.sleep(0.1)
            ctypes.windll.user32.keybd_event(vk_code, 0, 2, 0)
            time.sleep(0.5)

            if key.upper() in ["S", "1", "2"]:
                VK_RETURN = 0x0D
                ctypes.windll.user32.keybd_event(VK_RETURN, 0, 0, 0)
                time.sleep(0.1)
                ctypes.windll.user32.keybd_event(VK_RETURN, 0, 2, 0)
                self.log(f"AUTO: Enviado '{key}' + ENTER para {hwnd}.")
            else:
                self.log(f"AUTO: Enviado '{key}' para {hwnd}.")
            
            return True
        except Exception as e:
            self.log(f"Erro ao enviar tecla: {e}")
            return False

if __name__ == "__main__":
    root = tk.Tk()
    app = TefDashboard(root)
    root.mainloop()
