import pandas as pd
import os

def ler_planilha(caminho_arquivo: str) -> pd.DataFrame:
    """Lê a planilha Excel e retorna um DataFrame do Pandas."""
    if not os.path.exists(caminho_arquivo):
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho_arquivo}")
    
    try:
        # Lê todas as colunas como string - facilita limpeza
        df = pd.read_excel(caminho_arquivo, dtype=str)
        return df
    except Exception as e:
        raise RuntimeError(f"Erro ao processar o arquivo Excel: {str(e)}")