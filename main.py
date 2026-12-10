import requests
import time
import json
import os
import re
import shutil
import threading
import pandas as pd
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from urllib.parse import urljoin
from telegram.ext import Updater, CommandHandler
from tools import save_file


load_dotenv()
TOKEN = os.environ['BOT_TOKEN']


def load_chats():
    if os.path.exists('chats.json'):
        with open('chats.json', 'r') as f:
            return json.load(f)
    return []


def save_chat(chat_id):
    chats = load_chats()
    if chat_id not in chats:
        chats.append(chat_id)
        with open('chats.json', 'w') as f:
            json.dump(chats, f)


def get_shedule_link(url):
    a = 0
    while a != 1:
        try:
            with requests.Session() as session:
                session.trust_env = False
                response = session.get(url, timeout=30)
                response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            all_links = soup.find_all('a', href=True)
            data = {
                "site": "https://school-200.ru",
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
            a += 1
            return result["links"]["—_5-11_классы_—"]['url']
        except Exception:
            continue


def get_shedule_date(filepath):
    df = pd.read_excel(filepath, header=None, nrows=15)
    for value in df.values.flatten():
        if isinstance(value, str):
            match = re.search(r'\bна\s+([А-Яа-яЁё]+,\s*\d{2}\.\d{2}\.\d{4})', value)
            if match:
                return match.group(1)
    return None


def send_start_message(bot, chat_id):
    filepath = 'shedules/actual_changes.xls'
    bot.send_message(chat_id=chat_id, text='''👋 Привет! Я твой личный бот-помощник.
Я помогу облегчить твою школьную жизнь. Со мной тебе больше не нужно будет постоянно проверять сайт школы с целью найти там свежее расписание, это за тебя сделаю я!
Как только появится новое расписание я сразу скину его тебе.
После этого сообщения тебе больше ничего не нужно делать, расписание будет само появляться в этом чате.''')
    with open(filepath, 'rb') as shedule:
        bot.send_document(chat_id=chat_id, document=shedule)
    bot.send_message(chat_id=chat_id, text='⬆️Последнее актуальное расписание⬆️')


def start(update, context):
    chat_id = update.effective_chat.id
    save_chat(chat_id)
    send_start_message(context.bot, chat_id)


def send_to_all(bot, filepath, text):
    for chat_id in load_chats():
        try:
            with open(filepath, 'rb') as shedule:
                bot.send_document(chat_id=chat_id, document=shedule)
            bot.send_message(chat_id=chat_id, text=text)
        except Exception:
            pass
        time.sleep(0.05)


def send_actual_changes(update, context):
    chat_id = update.effective_chat.id
    filepath = 'shedules/actual_changes.xls'
    with open(filepath, 'rb') as shedule:
        context.bot.send_document(chat_id=chat_id, document=shedule)
    context.bot.send_message(chat_id=chat_id, text='⬆️Последнее актуальное расписание⬆️')


def help(update, context):
    chat_id = update.effective_chat.id
    context.bot.send_message(chat_id=chat_id, text='Опишите свою проблему в форме: https://forms.gle/U7d5JZ3XpdEPpJ1o9')


def rate(update, context):
    chat_id = update.effective_chat.id
    context.bot.send_message(chat_id=chat_id, text='Оставьте свой отзыв в форме: https://forms.gle/VzpuHuX4tZBTjgC98')


def fetch_tomorrow_shedule(bot):
    while True:
        try:
            url = 'https://school-200.ru'
            shedule_url = get_shedule_link(url)
            tmp_path = 'shedules/new_shedule.xls'
            save_file(tmp_path, shedule_url)
            shedule_date = get_shedule_date(tmp_path)
            old_date = get_shedule_date('shedules/actual_changes.xls')
            if shedule_date:
                filename = f'schedule_{shedule_date[-10:].replace(".", "-")}_5-11.xls'
            else:
                filename = 'schedule_5-11.xls'
            filepath = f'shedules/{filename}'
            os.replace(tmp_path, filepath)
            first_file = pd.read_excel('shedules/actual_changes.xls')
            second_file = pd.read_excel(filepath)
            first_file = first_file.to_json(force_ascii=False)
            second_file = second_file.to_json(force_ascii=False)
            first_file = first_file.replace('null', '1')
            second_file = second_file.replace('null', '1')
            first_file = eval(first_file)
            second_file = eval(second_file)
            if first_file != second_file:
                if old_date != shedule_date:
                    if shedule_date:
                        text = '⬆️Расписание на ' + shedule_date + '⬆️'
                    else:
                        text = '⬆️Новое расписание⬆️'
                else:
                    text = '⬆️Повторные изменения в расписании⬆️'
                shutil.rmtree('shedules', ignore_errors=True)
                os.makedirs('shedules')
                save_file(filepath, shedule_url)
                send_to_all(bot, filepath, text)
                os.rename(filepath, 'shedules/actual_changes.xls')
            else:
                os.remove(filepath)
                time.sleep(10)
        except Exception:
            time.sleep(10)


def main():
    os.makedirs('shedules', exist_ok=True)
    proxy = {'proxy_url': 'socks5h://127.0.0.1:1080'}
    updater = Updater(TOKEN, request_kwargs=proxy)
    dispatcher = updater.dispatcher
    dispatcher.add_handler(CommandHandler('start', start))
    dispatcher.add_handler(CommandHandler('actual', send_actual_changes))
    dispatcher.add_handler(CommandHandler('help', help))
    dispatcher.add_handler(CommandHandler('rate', rate))
    threading.Thread(target=fetch_tomorrow_shedule, args=(updater.bot,), daemon=True).start()
    updater.start_polling()
    updater.idle()


if __name__ == '__main__':
    main()
