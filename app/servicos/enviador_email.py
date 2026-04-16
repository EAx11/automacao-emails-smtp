import smtplib
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def disparar_emails_reais(df_validos, config_smtp: dict, estado: dict, salvar_estado_callback):
    """Conecta ao servidor e dispara os e-mails reais individualmente."""
    
    print(f"\n[5/5] Conectando ao servidor SMTP ({config_smtp['host']})...")
    
    try:
        ##Abre a conexão com o provedor
        with smtplib.SMTP(config_smtp['host'], config_smtp['port']) as server:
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
                    msg = MIMEMultipart()
                    msg['Subject'] = estado.get("assunto_campanha", "Teste do Disparador Python")
                    msg['From'] = config_smtp['user']
                    msg['To'] = email
                    
                    corpo_html = f"""
                    <p>Olá, <b>{nome}</b>,</p>
                    <p>Este é um e-mail real enviado pelo sistema de automação para testes!</p>
                    <p>Se você recebeu isso, a integração com google funcionou perfeitamente.</p>
                    <p>Com o sucesso desse primeiro teste, o próximo passo é integrar as credenciais do SMTP</p>
                    <br><br>
                    <p><strong>Eliel ALexander || Dpto de TI - CRCGO</strong> </p>
                    """
                    msg.attach(MIMEText(corpo_html, 'html', 'utf-8'))

           
                    server.send_message(msg) ## --> comando que envia de fato o e-mail
                    
                    #Registro de logs do envio
                    estado["enviados_com_sucesso"].append(email)
                    salvar_estado_callback(estado)
                    print(f" -> [SUCESSO] Enviado para {nome} <{email}>")
                    
                    #Pausa p/ evitar spam
                    time.sleep(10) 

                except Exception as erro_envio:
                    print(f" -> [ERRO] Falha ao enviar para {email}: {str(erro_envio)}")
                    estado["falhas"].append({"Email": email, "erro": str(erro_envio)})
                    salvar_estado_callback(estado)
                    
    except Exception as erro_critico:
        print(f"\n[ERRO CRÍTICO] Falha na conexão com o servidor SMTP: {erro_critico}")
        print("Verifique suas credenciais'.")