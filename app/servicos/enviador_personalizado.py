import sys
import smtplib
import time
import os  #P/ verificar o arquivo da imagem
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage ##P/embutir a imagem
from email.utils import make_msgid, formatdate # Adicionado para metadados profissionais

def disparar_emails_pessoais(df_validos, config_smtp: dict, estado: dict, salvar_estado_callback, caminho_imagem: str):
    """Conecta ao servidor e dispara os e-mails reais individualmente."""
    
    print(f"\n[5/5] Conectando ao servidor SMTP ({config_smtp['host']})...")
    
    try:
        ##Abre a conexão com o provedor
        with smtplib.SMTP(config_smtp['host'], config_smtp['port']) as server:
            ##server.set_debuglevel(1)  ##Verificar comunicação via termial...
            server.starttls() #Inicia a criptografia obrigatória
            server.login(config_smtp['user'], config_smtp['pass'])
            print("[+] Autenticado com sucesso! Iniciando disparos reais...\n")

            for index, linha in df_validos.iterrows():
                nome = linha['Nome']
                email = linha['Email']

                # Verifica o JSON p/ evitar envio duplicado
                if email in estado.get("enviados_com_sucesso", []):
                    print(f" -> Pulando {email} (já enviado na sessão anterior)")
                    continue

                try:
                    # Gerando o e-mail
                    # Alterado para 'related' pra suportar a imagem embutida(CID)
                    msg = MIMEMultipart('related')
                    msg['Subject'] = estado.get("assunto_campanha", "Teste do Disparador Python")
                    msg['From'] = config_smtp['remetente']
                    msg['To'] = email
                    
                    # Injeção de cabeçalhos profissionais para validação de identidade
                    #dominio_seguro = config_smtp.get('dominio', 'automacao.local')
                    dominio_seguro = config_smtp.get('dominio') or config_smtp['remetente'].split('@')[-1]
                    msg['Message-ID'] = make_msgid(domain=dominio_seguro)
                    msg['Date'] = formatdate(localtime=True)
                    msg['X-Mailer'] = 'Sistema-Automacao-V1'
                                        
                    corpo_html = f"""
    <html>
        <body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #333; margin: 0; padding: 0; background-color: #f4f4f4;">
            
            <div style="display: none; max-height: 0px; overflow: hidden;">
            Olá {nome}, confira a nova infraestrutura de disparos dinâmicos do nosso sistema.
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
                        
                        <p>Olá, <strong>{nome}</strong>,</p>
                        
                        <p>Este é um e-mail real enviado pelo nosso novo <strong>motor de automação com injeção dinâmica de variáveis</strong>.</p>
                        
                        <p>O objetivo desta mensagem é validar a personalização de ponta a ponta e a estabilidade de conexões unitárias em nosso servidor SMTP. Se você está lendo isso, o pipeline conseguiu ler a base de dados, mapear sua identidade e processar a entrega individual com sucesso.</p>
                        
                        <p>Com a confirmação desta entrega, a arquitetura de disparos individualizados está oficialmente validada para o ambiente de produção.</p>
                        
                        <br>
                        <p style="margin-bottom: 0;">Atenciosamente,</p>
                        <p style="margin-top: 5px;"><strong>Eliel Alexander - EAx11</strong><br>Engenharia de Software</p>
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
                        <strong>Aviso:</strong> Esta é uma simulação de envio unitário personalizado pertencente a um cenário fictício. Os dados aqui mencionados não representam entidades reais.
                        </p>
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

                    # Lógica para anexar a imagem e bater com o cid:banner_campanha do HTML
                    if caminho_imagem and os.path.exists(caminho_imagem):
                        with open(caminho_imagem, 'rb') as img_file:
                            imagem_mime = MIMEImage(img_file.read())
                            imagem_mime.add_header('Content-ID', '<banner_campanha>')
                            msg.attach(imagem_mime)

           
                    server.send_message(msg) ## --> comando que envia de fato o e-mail
                    
                    #Registro de logs do envio
                    estado["enviados_com_sucesso"].append(email)
                    salvar_estado_callback(estado)
                    print(f" -> [SUCESSO] Enviado para {nome} <{email}>")
                    
                    #Pausa p/ evitar spam
                    time.sleep(5) 

                except Exception as erro_envio:
                    print(f" -> [ERRO] Falha ao enviar para {email}: {str(erro_envio)}")
                    estado["falhas"].append({"Email": email, "erro": str(erro_envio)})
                    salvar_estado_callback(estado)
                    # Nova trava de segurança inserida:
                    print(" -> [!] Conexão interrompida. Abortando loop para preservar estado.")
                    break
                    
    except Exception as erro_critico:
        print(f"\n[ERRO CRÍTICO] Falha na conexão com o servidor SMTP: {erro_critico}")
        print("Verifique suas credenciais'.")
        sys.exit(1)