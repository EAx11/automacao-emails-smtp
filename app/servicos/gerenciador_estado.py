import json
import os
from datetime import datetime

# Calculando a raiz do projeto de forma dinâmica (proteção contra o Code Runner)
DIRETORIO_ATUAL = os.path.dirname(os.path.abspath(__file__))
RAIZ_PROJETO = os.path.dirname(os.path.dirname(DIRETORIO_ATUAL))


CAMINHO_ARQUIVO_ESTADO = os.path.join(RAIZ_PROJETO, "estado", "progresso_envio.json")
CAMINHO_ARQUIVO_LOG = os.path.join(RAIZ_PROJETO, "logs", "historico_envios.txt")

def inicializar_estado(assunto_campanha: str) -> dict:
    """Cria a estrutura inicial vazia do estado."""
    
    return {
        "assunto_campanha": assunto_campanha,
        "enviados_com_sucesso": [],
        "falhas": []
    }

def carregar_estado(assunto_campanha: str) -> dict:
    """Lê o arquivo JSON. Se não existir ou o assunto mudar, cria um novo limpo."""
    os.makedirs(os.path.dirname(CAMINHO_ARQUIVO_ESTADO), exist_ok=True)
    
    if not os.path.exists(CAMINHO_ARQUIVO_ESTADO):
        estado = inicializar_estado(assunto_campanha)
        salvar_estado(estado)
        
        return estado
        
    try:
        with open(CAMINHO_ARQUIVO_ESTADO, 'r', encoding='utf-8') as f:
            estado_atual = json.load(f)
            
            ##Se assunto for diferente, é uma campanha nova. Resets json
            if estado_atual.get("assunto_campanha") != assunto_campanha:
                estado_novo = inicializar_estado(assunto_campanha)
                salvar_estado(estado_novo)
                return estado_novo
            
            estado_atual["falhas"] = [] ##Pra não influenciar saída da próxima execução
                
            return estado_atual
    except json.JSONDecodeError:
        # Arquivo corrompido
        return inicializar_estado(assunto_campanha)



def salvar_estado(estado: dict):
    """Salva o estado no arquivo JSON"""
    
    os.makedirs(os.path.dirname(CAMINHO_ARQUIVO_ESTADO), exist_ok=True)
    with open(CAMINHO_ARQUIVO_ESTADO, 'w', encoding='utf-8') as f:
        json.dump(estado, f, indent=4, ensure_ascii=False)

def finalizar_campanha(estado: dict):
    """Gera o log em .txt e mantém o JSON para conferência se houver falhas."""
    os.makedirs(os.path.dirname(CAMINHO_ARQUIVO_LOG), exist_ok=True)
    
    data_hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    assunto = estado.get("assunto_campanha", "Sem Assunto")
    sucessos = len(estado.get("enviados_com_sucesso", []))
    falhas = len(estado.get("falhas", []))
    total = sucessos + falhas
    
    linha_log = f"[{data_hora}] Campanha: '{assunto}' | Total processado: {total} | Sucessos: {sucessos} | Falhas: {falhas}\n"
    
    with open(CAMINHO_ARQUIVO_LOG, 'a', encoding='utf-8') as f:
        f.write(linha_log)
        
    ##Se não houveram falhas json eh deletado. 
    if falhas == 0:
        if os.path.exists(CAMINHO_ARQUIVO_ESTADO):
            os.remove(CAMINHO_ARQUIVO_ESTADO)
            print(f"\n[OK] Campanha concluída com 100% de sucesso. JSON removido.")
    else:
        print(f"\n[AVISO] Campanha finalizada com {falhas} falhas. O arquivo JSON foi mantido para reprocessamento.")
    
    print(f"[OK] Resumo salvo em 'logs/historico_envios.txt'")