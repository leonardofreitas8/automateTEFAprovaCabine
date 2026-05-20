import os
import sys

LOCK_FILE = "C:\\Users\\Dell\\tef_automation.lock"

def show_menu():
    print("\n==================================")
    print("   CONTROLE DE AUTOMAÇÃO TEF      ")
    print("==================================")
    status = "LIGADA" if os.path.exists(LOCK_FILE) else "DESLIGADA"
    print(f" Status Atual: {status}")
    print("----------------------------------")
    print(" 1. LIGAR Automação")
    print(" 2. DESLIGAR Automação")
    print(" 3. SAIR")
    print("----------------------------------")

def main():
    while True:
        show_menu()
        choice = input("Escolha uma opção: ")
        
        if choice == "1":
            with open(LOCK_FILE, "w") as f:
                f.write("ON")
            print("\n>>> AUTOMAÇÃO ATIVADA!")
        elif choice == "2":
            if os.path.exists(LOCK_FILE):
                os.remove(LOCK_FILE)
            print("\n>>> AUTOMAÇÃO DESATIVADA!")
        elif choice == "3":
            print("Saindo...")
            break
        else:
            print("Opção inválida.")

if __name__ == "__main__":
    main()
