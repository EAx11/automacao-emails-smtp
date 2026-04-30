import pandas as pd
import re

REGEX_Email = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'

def limpar_espacos(texto: str) -> str:
    
    """Remove espaços extras e caracteres invisíveis de uma string."""
    if pd.isna(texto):
        return ""
    return str(texto).strip()

def Email_eh_valido(Email: str) -> bool:
    """Verifica se a string possui um formato válido de e-mail."""
    if not Email:
        return False
    return bool(re.match(REGEX_Email, Email))

def processar_e_validar_base(df: pd.DataFrame) -> dict:
    """
    Limpa e valida a base de dados.
    Retorna um dicionário com os registros válidos e dos com erro.
    """
    df['Nome'] = df['Nome'].apply(limpar_espacos)
    df['Email'] = df['Email'].apply(limpar_espacos)
    
    ## Remove linhas onde Nome ou Email ficaram vazios após a limpeza
    df = df.dropna(subset=['Nome', 'Email'])
    df = df[(df['Nome'] != "") & (df['Email'] != "")]
    
    ##Apaga duplicatas de e-mail
    df = df.drop_duplicates(subset=['Email'])

    ##Separa válidos de inválidos
    mascara_validos = df['Email'].apply(Email_eh_valido)
    df_validos = df[mascara_validos].copy()
    df_erros = df[~mascara_validos].copy()

    return {
        "validos": df_validos,
        "erros": df_erros
    }