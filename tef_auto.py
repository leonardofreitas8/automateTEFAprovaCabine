import time
import os

def check_for_resp():
    # Caminho onde o SiTef grava a resposta
    return os.path.exists("C:\\TEF_DIAL\\resp\\IntPos.001")

def main():
    print("Monitorando transação TEF...")
    while True:
        # Se houver uma transação em curso (arquivo .STS existe mas .001 ainda não)
        if os.path.exists("C:\\TEF_DIAL\\resp\\IntPos.STS") and not os.path.exists("C:\\TEF_DIAL\\resp\\IntPos.001"):
            # Aqui entraríamos com a lógica de clique se tivéssemos a biblioteca instalada.
            # Como não temos, vamos tentar a última Tag de bypass antes da automação pesada.
            pass
        time.sleep(1)

if __name__ == "__main__":
    main()
