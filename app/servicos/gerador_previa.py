import pandas as pd
import os

def exportar_resultados(df_validos: pd.DataFrame, df_erros: pd.DataFrame, diretorio_saida: str = "dados/saida"):
    """Salva os dados processados em arquivos Excel para auditoria."""
    # Garante que a pasta de saída existe
    os.makedirs(diretorio_saida, exist_ok=True)
    
    # Só exporta se houver dados
    if not df_validos.empty:
        caminho_validos = os.path.join(diretorio_saida, "contatos_validos.xlsx")
        df_validos.to_excel(caminho_validos, index=False)
    
    if not df_erros.empty:
        caminho_erros = os.path.join(diretorio_saida, "contatos_invalidos.xlsx")
        df_erros.to_excel(caminho_erros, index=False)

def exibir_resumo_previa(df_validos: pd.DataFrame, df_erros: pd.DataFrame):
    """Exibe um resumo direto no terminal sobre o processamento da base."""
    total_validos = len(df_validos)
    total_erros = len(df_erros)
    total = total_validos + total_erros
    
    print("\n" + "="*45)
    print("           RESUMO DO PROCESSAMENTO")
    print("="*45)
    print(f"Total de registros lidos:   {total}")
    print(f"E-mails VÁLIDOS (prontos):  {total_validos}")
    print(f"E-mails INVÁLIDOS (erros):  {total_erros}")
    print("="*45)
    print("Arquivos de auditoria gerados em 'dados/saida/'.\n")