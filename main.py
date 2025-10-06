import requests
import datetime
import time
import os
import shutil
import telegram
import pandas as pd
from bs4 import BeautifulSoup
from telegram.ext import Updater, CommandHandler


TOKEN = '7218907002:AAGV_ZMznbohSyLuO9Ex4xMVnKOLFm-NacM'


def get_tomorrow_date():
    today_date = datetime.date.today()
    tomorrow_date = today_date + datetime.timedelta(days=1)
    tomorrow_date = datetime.datetime.strptime(str(tomorrow_date), '%Y-%m-%d').strftime('%d-%m-%Y')
    return tomorrow_date


def save_file(filepath, url):
    response = requests.get(url)
    response.raise_for_status()
    with open(filepath, 'wb') as file:
        file.write(response.content)


def fetch_tomorrow_shedule(update, context):
    bot = telegram.Bot(token=TOKEN)
    chat_id = update.message.chat_id
    send_start_message(bot, chat_id)
    while True:
        tomorrow_date = get_tomorrow_date()
        url = 'https://school-200.ru'
        page = requests.get(url)
        soup = BeautifulSoup(page.text, 'html.parser')
        all_a = soup.findAll('a')
        shedule_url = url + all_a[98].get('href')
        filename = f'schedule_{tomorrow_date}_5-11.xls'
        filepath = f'shedules/{filename}'
        save_file(filepath, shedule_url)
        first_file = pd.read_excel('shedules/actual_changes.xls')
        second_file = pd.read_excel(filepath)
        first_file = first_file.to_json()
        second_file = second_file.to_json()
        if first_file != second_file:
            shutil.rmtree('shedules', ignore_errors=True)
            os.makedirs('shedules')
            save_file(filepath, shedule_url)
            with open(filepath, 'rb') as shedule:
                bot.send_document(chat_id=chat_id, document=shedule)
            bot.send_message(chat_id=chat_id, text='⬆️Расписание на '+tomorrow_date+'⬆️')
            os.rename(filepath, 'shedules/actual_changes.xls')
        else:
            os.remove(filepath)
            time.sleep(300)


def send_start_message(bot, chat_id):
    bot.send_message(chat_id=chat_id, text='''👋 Привет! Я твой личный бот-помощник.
Я помогу облегчить твою школьную жизнь. Со мной тебе больше не нужно будет постоянно проверять сайт школы с целью найти там свежее расписание, это за тебя сделаю я!
Как только на сайте появится новое расписание я сразу скину его тебе.
После этого сообщения тебе больше ничего не нужно делать, расписание будет само появляться в этом чате.''')


def main():
    os.makedirs('shedules', exist_ok=True)
    updater = Updater(TOKEN)
    dispatcher = updater.dispatcher
    dispatcher.add_handler(CommandHandler('start', fetch_tomorrow_shedule))
    updater.start_polling()
    updater.idle()


if __name__ == '__main__':
    main()
