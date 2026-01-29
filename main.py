import os
import telebot
import lmstudio as lms
from dotenv import load_dotenv


#esse codigo é um bot telegram que usa o lmstudio para responder perguntas usando um modelo local

load_dotenv() #ok
SERVER_API_HOST = os.getenv("SERVER_API_HOST")
CHAVE_TELEGRAM = os.getenv("CHAVE_TELEGRAM")
USUARIOS_AUTORIZADOS = [int(os.getenv("USUARIO_1"))]  # IDs dos usuários autorizados a usar o bot
lms.configure_default_client(SERVER_API_HOST)

modelo = "google/gemma-3-4b"
prompt_inicial = "voce é um robo e diz bib e bop no fim da frase."

model = lms.llm(modelo)
print(f"Modelo {modelo} carregado com sucesso.", flush=True)
bot = telebot.TeleBot(CHAVE_TELEGRAM)
chat = lms.Chat()
chat.add_system_prompt(prompt_inicial)

def auditorada(func):
    """Decorador para verificar se o usuário está autorizado"""
    def checagem(message):
        if not message.from_user.id in USUARIOS_AUTORIZADOS:
            bot.reply_to(message, "Você não tem permissão para usar este bot.")
            return
        return func(message)
    return checagem

@bot.message_handler(commands=['start', 'help'])
@auditorada
def boas_vindas(message):
    bot.reply_to(message, "Bem-vindo ao bot.")

@bot.message_handler(func=lambda message: True)
@auditorada
def resp_llm(message):
    try:
        # Envia indicador de digitação
        bot.send_chat_action(message.chat.id, 'typing')

        chat.add_user_message(message.text)  # adiciona a mensagem do usuário ao chat
        # usando o chat para manter o contexto      
        resposta = model.respond(chat)  
        chat.add_assistant_response(resposta)  # adiciona a resposta do assistente
        bot.reply_to(message, resposta)
    except Exception as e:
        bot.reply_to(message, f"Erro ao processar a mensagem: {e}")




bot.polling()