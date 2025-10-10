import requests
import time
import json
import os
import shutil
import telegram
import pandas as pd
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from telegram.ext import Updater, CommandHandler
from tools import get_tomorrow_date, save_file


TOKEN = '7218907002:AAGV_ZMznbohSyLuO9Ex4xMVnKOLFm-NacM'


def get_shedule_link(url):
    response = requests.get(url)
    response.encoding = 'utf-8'
    soup = BeautifulSoup(response.text, 'html.parser')
    all_links = soup.find_all('a', href=True)
    data = {
        "site": "school-200.ru",
        "title": soup.title.text if soup.title else "Нет заголовка",
        "total_links": len(all_links),
        "links": {}
    }
    for i, link in enumerate(all_links, 1):
        link_text = link.get_text(strip=True)
        link_href = link.get('href')
        absolute_url = urljoin(url, link_href)
        if link_text:
            key_base = link_text.replace(' ', '_').replace('/', '_').lower()[:30]
            key = key_base
        else:
            key = "no_text"
        data["links"][key] = {
            "url": absolute_url
        }
    result = json.dumps(data, ensure_ascii=False, indent=2)
    result = json.loads(result)
    return result["links"]["—_5-11_классы_—"]['url']


def fetch_tomorrow_shedule(update, context):
    bot = telegram.Bot(token=TOKEN)
    chat_id = update.message.chat_id
    send_start_message(bot, chat_id)
    while True:
        tomorrow_date = get_tomorrow_date()
        url = 'https://school-200.ru'
        shedule_url = get_shedule_link(url)
        base_filename = f'schedule_{tomorrow_date}_5-11'
        filepath = f'shedules/{base_filename}.xls'
        counter = 1
        while os.path.exists(filepath):
            counter += 1
            filepath = f'shedules/{base_filename}_{counter}.xls'
        save_file(filepath, shedule_url)
        first_file = pd.read_excel('shedules/actual_changes.xls')
        second_file = pd.read_excel(filepath)
        first_file = first_file.to_json()
        second_file = second_file.to_json()
        if first_file != second_file:
            shutil.rmtree('shedules', ignore_errors=True)
            os.makedirs('shedules')
            final_filepath = f'shedules/{base_filename}.xls'
            counter = 1
            while os.path.exists(final_filepath):
                counter += 1
                final_filepath = f'shedules/{base_filename}({counter}).xls'
            save_file(final_filepath, shedule_url)
            with open(final_filepath, 'rb') as shedule:
                bot.send_document(chat_id=chat_id, document=shedule)
            if counter > 1:
                version_text = '(повторное изменение)'
            else:
                version_text = ''
            bot.send_message(chat_id=chat_id, text=f'⬆️Расписание на {tomorrow_date}{version_text}⬆️')
            os.rename(final_filepath, 'shedules/actual_changes.xls')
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
