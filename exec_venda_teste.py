from tef_rede import tef_manager
import time
import sys

def disparar_venda():
    # Verifica se o usuário quer Crédito (passando '2' como argumento)
    tipo = "1"
    if len(sys.argv) > 1 and sys.argv[1] == "2":
        tipo = "2"
        print("Iniciando transação de R$ 1,00 via TEF (MODO CRÉDITO)...")
    else:
        print("Iniciando transação de R$ 1,00 via TEF (MODO DÉBITO)...")

    sucesso, msg = tef_manager.iniciar_venda(1.00, "CABINE-01", tipo=tipo)
    
    if sucesso:
        print(f"Sucesso: {msg}")
        print("Aguardando interação no Painel de Controle...")
    else:
        print(f"Falha ao iniciar: {msg}")

if __name__ == "__main__":
    disparar_venda()
