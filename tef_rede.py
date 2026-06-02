import os
import time
import threading

# Caminhos padrão do Gerenciador TEF Modular (C:\Client)
REQ_DIR = "C:\\Client\\Req"
RESP_DIR = "C:\\Client\\Resp"
REQ_FILE = os.path.join(REQ_DIR, "IntPos.001")
RESP_FILE = os.path.join(RESP_DIR, "IntPos.001")

class TEFRede:
    def __init__(self):
        self.status = "IDLE"
        self.mensagem = "Pronto para venda"
        self.ultima_transacao = None
        self._lock = threading.Lock()
        
        # Cria diretórios se não existirem (para evitar erros de IO)
        if not os.path.exists(REQ_DIR): os.makedirs(REQ_DIR, exist_ok=True)
        if not os.path.exists(RESP_DIR): os.makedirs(RESP_DIR, exist_ok=True)

    def iniciar_venda(self, valor, id_cabine, tipo="1"):
        with self._lock:
            if self.status != "IDLE":
                return False, "Já existe uma transação em curso"
            
            self.status = "WAITING_CARD"
            self.mensagem = f"Aguardando PinPad: R$ {valor:.2f}"
            
            # Salva o tipo de pagamento para o Dashboard ler (1=Débito, 2=Crédito)
            try:
                with open("C:\\Users\\Dell\\tef_type.txt", "w") as f:
                    f.write(tipo)
            except: pass

            # Limpa arquivos de resposta antigos
            if os.path.exists(RESP_FILE): os.remove(RESP_FILE)
            
            valor_formatado = str(int(valor * 100)) # Valor em centavos
            identificador = int(time.time()) % 1000000

            # Gera o arquivo de requisição CRT (Venda) com campos de rede e moeda
            conteudo = [
                "000-000 = CRT",
                f"001-000 = {identificador}",
                "002-000 = 0",               # Rede Default
                f"003-000 = {valor_formatado}",
                "004-000 = 0",               # Moeda Real
                "999-999 = 0"
            ]
            
            try:
                # Removemos campos desnecessários (002-000 e 004-000) que podem forçar menu ADM
                with open(REQ_FILE, "w") as f:
                    f.write("\n".join(conteudo))
                print(f"DEBUG: Arquivo CRT criado em {REQ_FILE}")
            except Exception as e:
                return False, f"Erro ao acessar pasta TEF: {str(e)}"

        # Inicia monitoramento da resposta em background
        threading.Thread(target=self._monitorar_resposta).start()
        return True, "Enviado para o PinPad"

    def _monitorar_resposta(self):
        timeout = 60 # 1 minuto para o cliente passar o cartão
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            if os.path.exists(RESP_FILE):
                try:
                    with open(RESP_FILE, "r") as f:
                        dados = f.read()
                    
                    # Verifica se foi aprovado (Código 000-000 = CRT e 009-000 = 0 para Sucesso)
                    if "009-000 = 0" in dados:
                        with self._lock:
                            self.status = "SUCCESS"
                            self.mensagem = "PAGAMENTO APROVADO!"
                    else:
                        with self._lock:
                            self.status = "ERROR"
                            self.mensagem = "Transação Negada/Cancelada"
                    
                    # Remove o arquivo de resposta após ler
                    time.sleep(1)
                    os.remove(RESP_FILE)
                    break
                except: pass
            
            time.sleep(0.5)
            
        with self._lock:
            if self.status == "WAITING_CARD":
                self.status = "ERROR"
                self.mensagem = "Tempo esgotado no PinPad"
            
            time.sleep(5)
            self.status = "IDLE"
            self.mensagem = "Pronto para venda"

    def obter_status(self):
        with self._lock:
            return {"status": self.status, "mensagem": self.mensagem}

    def cancelar(self):
        if os.path.exists(REQ_FILE): os.remove(REQ_FILE)
        with self._lock:
            self.status = "IDLE"
            self.mensagem = "Cancelado"
            return True

tef_manager = TEFRede()
