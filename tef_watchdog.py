import time
import os

INI_PATH = r"C:\Client\PDVCliSiTef.ini"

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

def monitor_config():
    print(f"--- WATCHDOG TEF ATIVO ---")
    print(f"Monitorando: {INI_PATH}")
    
    while True:
        try:
            if os.path.exists(INI_PATH):
                with open(INI_PATH, "r", encoding="ascii", errors="ignore") as f:
                    content = f.read()
                
                # Se encontrar a marca de reset (Empresa=INVALIDO ou IP=0.0.0.0)
                if "Empresa=INVALIDO" in content or "Ip=0.0.0.0" in content:
                    print(f"[{time.strftime('%H:%M:%S')}] Detectado RESET na configuração! Restaurando...")
                    with open(INI_PATH, "w", encoding="ascii") as f:
                        f.write(CORRECT_CONTENT)
                    print("Configuração restaurada com sucesso.")
            
        except Exception as e:
            print(f"Erro no Watchdog: {e}")
            
        time.sleep(2) # Verifica a cada 2 segundos

if __name__ == "__main__":
    monitor_config()
