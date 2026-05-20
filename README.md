# Automação TEF - Aprova Farma 💳

Este repositório contém os scripts de automação para o fluxo de pagamento TEF (SiTef/Fiserv) da cabine Aprova Farma.

## 🚀 Componentes Principais

- **tef_dashboard.py:** Interface gráfica (Tkinter) para controle da automação, visualização de logs e gerenciamento do Watchdog.
- **tef_rede.py:** Módulo de integração que gera arquivos CRT e monitora as respostas do SiTef.
- **tef_watchdog.py:** Monitor de configuração que restaura automaticamente o `PDVCliSiTef.ini` caso seja resetado pelo sistema.
- **exec_venda_teste.py:** Script utilitário para disparar transações de teste (Débito/Crédito).
- **config_backup/:** Cópias de segurança dos arquivos de configuração originais do SiTef.

## ⚙️ Funcionamento

A automação utiliza uma estratégia híbrida de envio de teclas (`PostMessage` + `keybd_event`) para interagir com as janelas do SiTef, garantindo que o fluxo de pagamento (especialmente Crédito em 2 estágios) seja concluído sem intervenção manual.

## 🛠️ Requisitos

- Python 3.x
- Bibliotecas: `tkinter`, `ctypes`, `threading`

---
*Desenvolvido para uso exclusivo na cabine Aprova Farma.*
