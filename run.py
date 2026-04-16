import sys
import os

# Faz com que raiz do projeto seja o diretório de trabalho atual
DIRETORIO_BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(DIRETORIO_BASE)

from app.servicos.leitor_excel import ler_planilha
from app.servicos.normalizador_colunas import padronizar_colunas
from app.servicos.validador_dados import processar_e_validar_base
from app.servicos.gerador_previa import exportar_resultados, exibir_resumo_previa

def iniciar_previa_dados(caminho_arquivo: str, diretorio_saida: str):
    """Define fluxo de leitura, limpeza e prévia dos dados"""
    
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
    
    # Agora passamos o diretório absoluto para a função exportar
    exportar_resultados(resultado["validos"], resultado["erros"], diretorio_saida)
    exibir_resumo_previa(resultado["validos"], resultado["erros"])
    
    return resultado["validos"]


if __name__ == "__main__":
    #Pra não ter problema com diretório que python vai buscar
    CAMINHO_TESTE = os.path.join(DIRETORIO_BASE, "dados", "entrada", "contatos_teste.xlsx")
    DIRETORIO_SAIDA = os.path.join(DIRETORIO_BASE, "dados", "saida")
    
    #Fluxo -  passando ambos os caminhos(diretorios entrada e saida de excell)
    df_pronto_para_envio = iniciar_previa_dados(CAMINHO_TESTE, DIRETORIO_SAIDA)
