import os
from dotenv import load_dotenv

# Carregar variáveis do arquivo .env
load_dotenv()

def obter_configuracoes_smtp() -> dict:
    """Busca as credenciais de e-mail de forma segura e limpa espaços extras."""
    
    ##limpando sujeiras invisíveis com .strip()
    host = os.getenv("SMTP_HOST", "").strip()
    user = os.getenv("SMTP_USER", "").strip()
    senha = os.getenv("SMTP_PASS", "").strip()
    remetente = os.getenv("EMAIL_REMETENTE", "").strip()
    
    
    #Validação de seguranca
    if not all([host, user, senha, remetente]):
        raise ValueError("Configurações incompletas! Verifique seu arquivo .env (Host, User, Pass e Remetente)!")
        
    return {
        "host": host,
        "port": int(os.getenv("SMTP_PORT", 587)),
        "user": user,
        "pass": senha,
        "remetente": remetente,
        "dominio": os.getenv("DOMINIO_EMAIL")
    }