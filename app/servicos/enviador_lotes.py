import smtplib
import time
import os
import sys
import uuid # Adicionado para gerar ID único
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.utils import make_msgid, formatdate # Adicionado para metadados profissionais

def montar_email_mestre(assunto: str, remetente: str, caminho_imagem: str, dominio: str) -> MIMEMultipart:
    msg = MIMEMultipart('related')
    msg['Subject'] = assunto
    msg['From'] = remetente
    
    ##AJUSTE CRUCIAL: Preenche o 'To' para o servidor não estranhar o campo vazio -> demostrou dificuldade na entrega quando não marquei
    msg['To'] = f"Automator - EAx11 <{remetente}>"


    #Uso de Cabeçalhos profissionais para evitar bloqueio do servidor local    
        ##Extrai o domínio do remetente para o Message-ID
        ##Se der erro na extração usa 'automacao.local'

    msg['Message-ID'] = make_msgid(domain=dominio)
    msg['Date'] = formatdate(localtime=True)
    msg['X-Mailer'] = 'Sistema-Automacao-V1'
    msg['Precedence'] = 'bulk' # Header para envio em lote
    msg['List-Unsubscribe'] = f'<mailto:{remetente}?subject=unsubscribe>' # Header para evitar spam
    
    # Gerador de ID único para "enganar" o filtro de spam de lote
    id_unico_lote = str(uuid.uuid4())[:12]
    
    #HTML chama a imagem dentro dele (Estrutura unificada com o personalizado)
    corpo_html = f"""
    <html>
        <body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #333; margin: 0; padding: 0; background-color: #f4f4f4;">
            
            <div style="display: none; max-height: 0px; overflow: hidden;">
            Atualização sobre a nova infraestrutura de disparos em lote do nosso sistema. (Ref: {id_unico_lote})
            </div>

            <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f4f4f4; padding: 20px;">
            <tr>
                <td align="center">
                <table width="600" cellpadding="0" cellspacing="0" style="background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    
                    <tr>
                    <td align="center">
                        <img src="cid:banner_campanha" alt="Informativo Tech Solutions" style="display: block; width: 100%; max-width: 600px; height: auto;">
                    </td>
                    </tr>

                    <tr>
                    <td style="padding: 40px; text-align: left; line-height: 1.8;">
                        <h2 style="color: #4338ca; margin-top: 0;">Informativo de Engenharia</h2>
                        
                        <p>Olá,</p>
                        
                        <p>Este é um e-mail real enviado em lote pelo nosso novo <strong>sistema de automação para testes de carga e escalabilidade</strong>.</p>
                        
                        <p>O objetivo desta mensagem é validar a arquitetura de disparos assíncronos e a integração com servidores SMTP de alta disponibilidade. Se você está lendo isso, o motor de automação conseguiu processar o envio corretamente para todo o lote, preservando a integridade do payload.</p>
                        
                        <p>Com o sucesso deste teste de stress, o núcleo de processamento em massa do nosso sistema está oficialmente validado para grandes volumes de dados.</p>
                        
                        <br>
                        <p style="margin-bottom: 0;">Atenciosamente,</p>
                        <p style="margin-top: 5px;"><strong>Eliel Alexander</strong><br>Engenharia de Software</p>
                    </td>
                    </tr>

                    <tr>
                    <td style="background-color: #f9f9f9; padding: 20px; text-align: center; font-size: 12px; color: #777; border-top: 1px solid #eeeeee;">
                        <p style="margin: 5px 0;"><strong>Projeto de Demonstração (Portfólio)</strong></p>
                        <p style="margin: 5px 0;">Código-fonte disponível no GitHub.</p>
                        <p style="margin: 15px 0;">
                        <a href="#" style="color: #4338ca; text-decoration: none;">Repositório do Projeto</a> | 
                        <a href="#" style="color: #4338ca; text-decoration: none;">Contato do Desenvolvedor</a>
                        </p>
                        <p style="font-style: italic; color: #b91c1c; margin-top: 15px;">
                        <strong>Aviso:</strong> Esta é uma simulação de envio em lote pertencente a um cenário fictício. Os dados e empresas aqui mencionados não representam entidades reais.
                        </p>
                        <p style="font-size: 1px; color: #f9f9f9;">Lote ID: {id_unico_lote}</p>
                    </td>
                    </tr>

                </table>
                </td>
            </tr>
            </table>
        </body>
    </html>
    """
    msg.attach(MIMEText(corpo_html, 'html', 'utf-8'))

    ###leitura da imagem do compitador
    if caminho_imagem and os.path.exists(caminho_imagem):
        with open(caminho_imagem, 'rb') as img_file:
            imagem_mime = MIMEImage(img_file.read())
            ##Define o ID da imagem para bater com o src="cid:banner_campanha" do HTML
            imagem_mime.add_header('Content-ID', '<banner_campanha>')
            msg.attach(imagem_mime)
    else:
        print(f"[AVISO] - imagem não encontrada no caminho: {caminho_imagem}\n Verifique se o nome está correto")

    return msg


##tratamento de blocos
def disparar_em_bloco_cco(df_validos, config_smtp: dict, estado: dict, salvar_estado_callback, caminho_imagem: str):
    """Fatia a lista de contatos e envia em blocos usando Cópia Oculta (BCC)."""
    
    TAMANHO_DO_LOTE = 10 # Qtd de destinatário por vez
    ##PAUSA_ENTRE_LOTES = 10*60 ## Espera entre cada lote enviado 10 min
    PAUSA_ENTRE_LOTES = 60 ##Pausa exclusiva p/ teste


    #Analisa quem já recebeu (verificando o JSON)
    emails_ja_enviados = set(estado.get("enviados_com_sucesso", []))
    lista_pendentes = [email for email in df_validos['Email'] if email not in emails_ja_enviados]
    
    total_pendentes = len(lista_pendentes)
    if total_pendentes == 0:
        print("\n[!] Todos os contatos desta lista já receberam o e-mail.")
        return

    print(f"\n[5/5] Iniciando envio em bloco para {total_pendentes} contatos...")
    print(f" -> Estratégia: Lotes de {TAMANHO_DO_LOTE} e-mails por vez.")

    #Monta o E-mail Padrão UMA ÚNICA VEZ -> mesmo e-mail para todos os contatos
    assunto = estado.get("assunto_campanha", "Sistemas de envio SMTP")
    
    # Correção do domínio para o ID (evita o automacao.local se o .env falhar)
    dominio_seguro = config_smtp.get('dominio') or config_smtp['remetente'].split('@')[-1]

    #traz remetente do config_smtp['remetente']
    msg_mestre = montar_email_mestre(
        assunto, 
        config_smtp['remetente'], 
        caminho_imagem, 
        dominio_seguro
    )
    
    # Converte o e-mail para texto puro (necessário para o método sendmail)
    mensagem_em_texto = msg_mestre.as_string()

    #Divisão da lista
    for i in range(0, total_pendentes, TAMANHO_DO_LOTE):
        #Pega a próxima parte dos contatos (ex: do 0 ao 400, depois do 400 ao 800)
        lote_atual = lista_pendentes[i : i + TAMANHO_DO_LOTE]
        
        print(f" -> Disparando lote {int(i/TAMANHO_DO_LOTE) + 1} ({len(lote_atual)} e-mails)...")
        
        try:
            # O loop agora engloba a conexão SMTP, abrindo e fechando para cada lote
            with smtplib.SMTP(config_smtp['host'], config_smtp['port']) as server:
                server.starttls()
                server.login(config_smtp['user'], config_smtp['pass'])
                
                ## O método sendmail recebe uma lista de e-mail e coloca todos em CCO.
                #remetente do envelope (from_addr) vem do .env
                server.sendmail(
                    from_addr=config_smtp['remetente'],
                    to_addrs=lote_atual, #Lista inteira de uma vez
                    msg=mensagem_em_texto
                )
            
            ##qd sai do bloco 'with', a conexão SMTP é encerrada automaticamente
            
            #Atualiza o estado por lote
            estado["enviados_com_sucesso"].extend(lote_atual)
            salvar_estado_callback(estado)
            print("  [OK] Lote enviado e salvo no estado!")
            
            ##Pausa de segurança (menos se for o último lote)
            if (i + TAMANHO_DO_LOTE) < total_pendentes:
                print(f"    [Pausa] Aguardando {PAUSA_ENTRE_LOTES}s para proteção de reputação no servidor...")
                time.sleep(PAUSA_ENTRE_LOTES)

        except Exception as erro_lote:
            print(f"    [ERRO] Falha ao enviar o lote atual: {str(erro_lote)}")
            for email in lote_atual:
                estado["falhas"].append({"email": email, "erro": "Falha no envio em lote"})
            salvar_estado_callback(estado)
            ##Break de segurança inserido p/ evitar bloqueio caso a internet caia
            print("    [!] Operação em lotes suspensa devido ao erro. Verifique a conexão.")
            break 
