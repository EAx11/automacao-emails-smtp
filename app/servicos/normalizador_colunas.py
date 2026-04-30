import pandas as pd

VARIACOES_NOME = ['nome', 'Nome', 'NOME', 'Nome do Profissional', 'Nome Completo', 'nome completo' ]
VARIACOES_EMAIL = ['email', 'Email', 'e-mail', 'E-mail', 'E-MAIL']

def padronizar_colunas(df: pd.DataFrame) -> pd.DataFrame:
    
   ##Renomeia as colunas do DataFrame para o padrão adequado ('nome', 'email')#
    colunas_atuais = {coluna: coluna.strip().lower() for coluna in df.columns}
    novo_mapeamento = {}

    for col_original, col_limpa in colunas_atuais.items():
        if col_limpa in VARIACOES_NOME:
            novo_mapeamento[col_original] = 'Nome'
            
        elif col_limpa in VARIACOES_EMAIL:
            novo_mapeamento[col_original] = 'Email'

    # Renomeia e retorna apenas as colunas que importam
    df_padronizado = df.rename(columns=novo_mapeamento)
    
    if 'Nome' not in df_padronizado.columns or 'Email' not in df_padronizado.columns:
        raise ValueError("A planilha deve conter pelo menos uma coluna de 'Nome' e uma de 'Email'.")
        
    return df_padronizado[['Nome', 'Email']]