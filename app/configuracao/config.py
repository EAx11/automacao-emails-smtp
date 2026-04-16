import os
from dotenv import load_dotenv

#Carregar variáveis
load_dotenv()

def obter_configuracoes_smtp() -> dict:
    """Busca as credenciais de e-mail de forma segura."""
    host = os.getenv("SMTP_HOST")
    user = os.getenv("SMTP_USER")
    senha = os.getenv("SMTP_PASS")
    
    if not all([host, user, senha]):
        raise ValueError("Configurações incompletas! Verifique seu arquivo .env!")
        
    return {
        "host": host,
        "port": int(os.getenv("SMTP_PORT", 587)),
        "user": user,
        "pass": senha
    }