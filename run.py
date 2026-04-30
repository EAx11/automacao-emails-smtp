import sys
import os
import pandas as pd 

DIRETORIO_BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(DIRETORIO_BASE)

from app.servicos.leitor_excel import ler_planilha
from app.servicos.normalizador_colunas import padronizar_colunas
from app.servicos.validador_dados import processar_e_validar_base
from app.servicos.gerador_previa import exportar_resultados, exibir_resumo_previa
from app.servicos.gerenciador_estado import carregar_estado, salvar_estado, finalizar_campanha
from app.configuracao.config import obter_configuracoes_smtp

# Importando as duas funcoes de envio
from app.servicos.enviador_personalizado import disparar_emails_pessoais
from app.servicos.enviador_lotes import disparar_em_bloco_cco

def iniciar_previa_dados(caminho_arquivo: str, diretorio_saida: str):
    print("[1/4] Iniciando leitura da planilha...")
    try:
        df_bruto = ler_planilha(caminho_arquivo)
    except Exception as e:
        print(f"Erro fatal ao ler o arquivo: {e}")
        sys.exit(1)
    
    print("[2/4] Padronizando colunas...")
    try:
        df_padronizado = padronizar_colunas(df_bruto)
    except ValueError as e:
        print(f"Erro ao padronizar o nome das colunas: {e}")
        sys.exit(1)
        
    print("[3/4] Limpando e validando e-mails...")
    resultado = processar_e_validar_base(df_padronizado)
    
    print("[4/4] Gerando arquivos de prévia...")
    exportar_resultados(resultado["validos"], resultado["erros"], diretorio_saida)
    exibir_resumo_previa(resultado["validos"], resultado["erros"])
    
    return resultado["validos"]

if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("="*50)
    print("   SISTEMA DE DISPARO DE E-MAILS - EAx11")
    print("="*50)
    print("Escolha o modo de operação:")
    print("[ 1 ] - Envio Personalizado (Individual, com Nome)")
    print("[ 2 ] - Envio em Bloco (Lotes CCO, Folder embutido)")
    print("[ 3 ] - Teste de Envio Manual (E-mail Único p/ Validação)") ##Nova Opção p/ testar um unico envio
    
    opcao = input("\nDigite a opção desejada (1, 2 ou 3): ").strip()
    
    if opcao not in ['1', '2', '3']:
        print("Opção inválida. Encerrando o sistema.")
        sys.exit(1)
        
    print("-" * 50)

    #Caminhos de entrada e saida de documentos 
    CAMINHO_TESTE = os.path.join(DIRETORIO_BASE, "dados", "entrada", "contatos_teste.xlsx")
    DIRETORIO_SAIDA = os.path.join(DIRETORIO_BASE, "dados", "saida")
    CAMINHO_IMAGEM = os.path.join(DIRETORIO_BASE, "dados", "entrada", "folder_teste.png")
    
    config_smtp = obter_configuracoes_smtp()
    ASSUNTO_CAMPANHA = "Informativo de Novo Sistema Automação"

    if opcao == '3': ##Teste com envio único
        email_destino = input("Digite o e-mail de destino para o teste: ").strip()
        nome_destino = input("Digite o nome do destinatário: ").strip()

        print(f"\n--- CONFIRMAÇÃO DE DADOS ---")
        print(f"Destinatário: {nome_destino}")
        print(f"E-mail: {email_destino}")
        confirmar = input("\nOs dados acima estão corretos? (S/N): ").strip().upper()

        if confirmar != 'S':
            print("Envio cancelado pelo usuário.")
            sys.exit(0)
            
        # Cria um DataFrame de uma linha para reaproveitar a lógica original
        df_pronto_para_envio = pd.DataFrame([{'Nome': nome_destino, 'Email': email_destino}])
        
        # Estado temporário para não sujar o histórico JSON principal
        estado_atual = {
            "enviados_com_sucesso": [], 
            "falhas": [], 
            "assunto_campanha": "Informativo de Teste Unitário CRC"
        }
        
        #Usa envio personalizado na opcao 3
        #Passado um salvar_estado que não faz nada p/ o teste não gravar arquivo
        disparar_emails_pessoais(df_pronto_para_envio, config_smtp, estado_atual, lambda x: None, CAMINHO_IMAGEM)
        print("\n[V] Teste manual concluído.")
        sys.exit(0)
        
    df_pronto_para_envio = iniciar_previa_dados(CAMINHO_TESTE, DIRETORIO_SAIDA)
    
    if df_pronto_para_envio.empty:
        print("Nenhum e-mail válido para envio. Encerrando.")
        sys.exit(0)

    estado_atual = carregar_estado(ASSUNTO_CAMPANHA)
    
    ##Resumo do envio para validação
    tipo_envio_texto = "Personalizado (Individual, com Nome)" if opcao == '1' else "Em Bloco (Lotes CCO)"
    total_emails = len(df_pronto_para_envio)
    remetente = config_smtp.get('remetente', 'Desconhecido')
    
    print("\n" + "="*50)
    print("   RESUMO DA CAMPANHA ANTES DO DISPARO")
    print("="*50)
    print(f"Tipo de Envio....: {tipo_envio_texto}")
    print(f"Assunto..........: {ASSUNTO_CAMPANHA}")
    print(f"Remetente........: {remetente}")
    print(f"Destinatários....: {total_emails} e-mails válidos processados")
    print("="*50)
    
    print("ATENÇÃO: Esta ação se conectará ao servidor oficial e realizará disparos reais.")
    confirmar_disparo = input("\n[?] Deseja iniciar o envio DEFINITIVO agora? (S/N): ").strip().upper()
    
    if confirmar_disparo != 'S':
        print("\n[X] Operação cancelada pelo usuário. Nenhum e-mail foi disparado.")
        sys.exit(0)
    
    
    
    if opcao == '1':
        disparar_emails_pessoais(df_pronto_para_envio, config_smtp, estado_atual, salvar_estado, CAMINHO_IMAGEM)
    elif opcao == '2':
        disparar_em_bloco_cco(df_pronto_para_envio, config_smtp, estado_atual, salvar_estado, CAMINHO_IMAGEM)
    
    finalizar_campanha(estado_atual)