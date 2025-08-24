import requests
import datetime
import time
import threading
import os
import shutil
import telegram
from telegram.ext import Updater, CommandHandler
from dotenv import load_dotenv


load_dotenv('secret_data.env')
TOKEN = os.getenv('TELEGRAM_TOKEN')


def get_tomorrow_date():
    global tomorrow_date
    while True:
        today_date = datetime.date.today()
        tomorrow_date = today_date + datetime.timedelta(days=1)
        tomorrow_date = datetime.datetime.strptime(
            str(tomorrow_date),
            '%Y-%m-%d'
            ).strftime('%d-%m-%Y')
        time.sleep(3600)


def save_file(filepath, url):
    response = requests.get(url)
    response.raise_for_status()
    with open(filepath, 'wb') as file:
        file.write(response.content)


def fetch_tomorrow_shedule(update, context):
    bot = telegram.Bot(token=TOKEN)
    chat_id = update.message.chat_id
    send_start_messages(bot, chat_id)
    while True:
        filename = f'changes_{tomorrow_date}_5-11.xls'
        filepath = f'shedules/{filename}'
        url = f'https://school-200.ru/doc/schedule/2025-2026/{filename}'
        try:
            save_file(filepath, url)
            shutil.rmtree('./shedules', ignore_errors=True)
            os.makedirs('shedules')
            save_file(filepath, url)
            with open(filepath, 'rb') as shedule:
                bot.send_document(chat_id=chat_id, document=shedule)
            bot.send_message(chat_id=chat_id, text='⬆️Расписание на '+tomorrow_date+'⬆️')
            time.sleep(57600)
        except requests.exceptions.HTTPError:
            time.sleep(300)


def send_start_messages(bot, chat_id):
    bot.send_message(chat_id=chat_id, text='''👋 Привет! Я твой личный бот-помошник.
Я помогу облегчить твою школьную жизнь. Со мной тебе больше не нужно будет постоянно проверять сайт школы с целью найти там свежее расписание, это за тебя сделаю я!
Как только на сайте появится новое расписание я сразу скину его тебе.
После этого сообщения тебе больше ничего не нужно делать, расписание будет само появляться в этом чате.
Вот последнее актуальное расписание ⬇️''')
    filename = 'shedules/' + os.listdir('shedules')[0]
    with open(filename, 'rb') as shedule:
        bot.send_document(chat_id=chat_id, document=shedule)
    bot.send_message(chat_id=chat_id, text='⬆️Расписание на '+os.listdir('shedules')[0][8:18]+'⬆️')


def main():
    os.makedirs('shedules', exist_ok=True)
    threading.Thread(target=get_tomorrow_date, daemon=True).start()
    updater = Updater(TOKEN)
    dispatcher = updater.dispatcher
    dispatcher.add_handler(CommandHandler('start', fetch_tomorrow_shedule))
    updater.start_polling()
    updater.idle()


if __name__ == '__main__':
    main()
