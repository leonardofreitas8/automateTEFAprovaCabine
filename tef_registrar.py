import os
import time

REQ_FILE = "C:\\TEF_DIAL\\req\\IntPos.001"

def registrar_terminal():
    print("Iniciando Registro de Terminal (ADM 1001)...")
    
    # Identificador único baseado no timestamp
    identificador = int(time.time()) % 1000000
    
    # Conteúdo para Registro de Terminal (Função 1001)
    conteudo = [
        "000-000 = ADM",             # Operação Administrativa
        f"001-000 = {identificador}", # Identificador
        "002-000 = 1001",            # Sub-função: Registro de Terminal
        "999-999 = 0"                # Fim
    ]
    
    try:
        if not os.path.exists(os.path.dirname(REQ_FILE)):
            os.makedirs(os.path.dirname(REQ_FILE), exist_ok=True)
            
        with open(REQ_FILE, "w") as f:
            f.write("\n".join(conteudo))
            
        print("Comando ADM 1001 enviado ao PDVSiTef.")
        print("Aguarde a janela de processamento e as confirmações automáticas...")
    except Exception as e:
        print(f"Erro ao criar arquivo de registro: {e}")

if __name__ == "__main__":
    registrar_terminal()
