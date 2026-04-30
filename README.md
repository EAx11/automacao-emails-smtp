# 🚀 Automator - EAx11 | Resilient Email Engine

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![Pandas](https://img.shields.io/badge/pandas-data_processing-150458.svg)
![SMTP](https://img.shields.io/badge/protocol-SMTP-red.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

O **Automator - EAx11** é um motor de automação SMTP de alta performance desenvolvido em Python, focado em entregabilidade e resiliência. Projetado originalmente para resolver gargalos de comunicação institucional, o sistema evoluiu para uma arquitetura modular capaz de lidar com disparos massivos (Lotes) e comunicações personalizadas (Unitárias) com proteção nativa contra bloqueios de servidores e falhas de rede.

## 🛠️ Diferenciais Técnicos

Diferente de scripts simples de envio de e-mail, este motor foi construído seguindo princípios de engenharia de software para cenários reais:

* **Persistência de Estado (Checkpointing):** Utiliza um gerenciador de estado JSON para garantir que, em caso de queda de internet ou interrupção do sistema, o envio nunca seja duplicado. O sistema retoma exatamente de onde parou.
* **Arquitetura de Conexão "Bater e Correr":** Implementa ciclos inteligentes de conexão/desconexão SMTP isolados por lote, evitando os famigerados *Timeouts* de ociosidade em servidores SaaS.
* **Higienização de Dados:** Camada de validação com **Pandas** que limpa, formata e normaliza planilhas Excel, filtrando e-mails malformados antes do processamento.
* **Injeção de Cabeçalhos Profissionais:** Configuração automática de `Message-ID` dinâmico (com fallback de domínio) e `X-Mailer`, aumentando o score de reputação do IP junto aos filtros antispam (Gmail, Outlook).
* **Segurança:** Blindagem de credenciais através de variáveis de ambiente (`.env`).

## 🏗️ Estrutura do Projeto

A arquitetura foi dividida focando na separação de responsabilidades (Clean Code):
```text
automacao-emails-smtp/
├── app/
│   ├── configuracao/    # Setup de variáveis e credenciais SMTP
│   ├── modelos/         # Classes e entidades de dados (ex: contatos.py)
│   └── servicos/        # Core business (motores de envio, validação, estado)
├── dados/
│   ├── entrada/         # Planilhas (.xlsx) e assets visuais
│   └── saida/           # Prévias de validação geradas pelo Pandas
├── estado/              # Arquivos JSON de persistência (Checkpointing)
├── logs/                # Histórico de envios e falhas (historico_envios.txt)
├── modelos_email/       # Templates HTML para os disparos
├── testes/              # Suíte de testes da aplicação
├── run.py               # Orquestrador Central (Interface CLI)
└── requirements.txt     # Dependências do projeto
```

## 🚀 Guia de Instalação

### 1. Pré-requisitos
* Python 3.10 ou superior.
* Git instalado.

### 2. Configuração do Ambiente
```bash
# Clone o repositório
git clone [https://github.com/EAx11/automacao-emails-smtp.git](https://github.com/EAx11/automacao-emails-smtp.git)

# Entre na pasta do projeto
cd automacao-emails-smtp

# Crie o ambiente virtual
python -m venv venv

# Ative o ambiente virtual:
# -> No Git Bash (Windows):
source venv/Scripts/activate
# -> No Prompt de Comando/PowerShell (Windows):
.\venv\Scripts\activate
# -> No Linux/macOS: 
source venv/bin/activate

# Instale as dependências
pip install -r requirements.txt
```

### 3. Variáveis de Ambiente
Crie um arquivo `.env` na raiz do projeto (use o `.env.example` como base) e preencha com suas credenciais:
```env
SMTP_HOST=email-ssl.exemplo.com
SMTP_PORT=587
SMTP_USER=seu-usuario_autenticacao
SMTP_PASS=sua-senha
EMAIL_REMETENTE=seu-email@dominio.com
DOMINIO_EMAIL=seu-dominio.com
```

## 📖 Tutorial de Operação

O sistema opera via CLI (Interface de Linha de Comando) com feedback de log em tempo real.

1. **Prepare os Dados:** Coloque sua base de contatos (ex: `contatos_teste.xlsx`) e a imagem da campanha (ex: `folder_teste.png`) na pasta `dados/entrada/`.
2. **Inicie o Motor:** 
   ```bash
   python run.py
   
```
3. **Selecione a Estratégia de Disparo:**
   * **[ 1 ] Modo Personalizado:** Renderiza o template HTML dinamicamente, injetando o nome de cada destinatário individualmente. Ideal para comunicações diretas e engajamento.
   * **[ 2 ] Modo Lote (CCO):** Alta performance. Processa um único payload e despacha para dezenas de contatos simultâneos via Cópia Oculta. Ideal para testar stress de carga e poupar banda de rede.
   * **[ 3 ] Modo Teste Unitário:** Valida o layout visual e a formatação SMTP enviando um único e-mail para o administrador antes do disparo oficial.
4. **Monitoramento:** 
   * Acompanhe o *stdout* no terminal para logs em tempo real. 
   * Consulte `logs/historico_envios.txt` para auditorias detalhadas.
   * Cheque a pasta `estado/` para validar as sessões salvas pelo JSON em caso de interrupções.

## 🔮 Roadmap (Planos Futuros)

O Automator EAx11 é uma base sólida pronta para escalar. O planejamento para a V2 inclui:

* **Interface Web de Configuração:** Desenvolver um painel frontend limpo e direto (possivelmente utilizando React) para facilitar o upload de planilhas e a configuração do `.env` sem depender do terminal.
* **Agendamento Assíncrono:** Implementação de integrações para disparos programados em horários estratégicos (CRON Jobs).
* **Gestor de Templates Dinâmico:** Leitura e seleção automática de múltiplos templates mapeados na pasta `modelos_email/`.

## 👤 Autor

**Eliel Alexander Lima Barcelos**  
*Desenvolvedor de Software | Graduando em Ciência da Computação*

---
