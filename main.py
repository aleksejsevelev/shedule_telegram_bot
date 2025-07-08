import requests
import datetime
import time
import threading
import os
import shutil


def get_tomorrow_date():
    global tomorrow_date
    while True:
        today_date = datetime.date.today()
        tomorrow_date = today_date + datetime.timedelta(days=1)
        tomorrow_date = datetime.datetime.strptime(
            str(tomorrow_date),
            '%Y-%m-%d'
            ).strftime('%d-%m-%Y')
        time.sleep(43200)


def save_file(filepath, url):
    response = requests.get(url)
    response.raise_for_status()
    with open(filepath, 'wb') as file:
        file.write(response.content)


def fetch_tomorrow_shedule():
    while True:
        filename = f'changes_{tomorrow_date}_5-11.xls'
        filepath = f'shedules/{filename}'
        url = f'https://school-200.ru/doc/schedule/2024-2025/{filename}'
        try:
            save_file(filepath, url)
            shutil.rmtree('./shedules', ignore_errors=True)
            os.makedirs('shedules')
        except requests.exceptions.HTTPError:
            time.sleep(300)


def main():
    os.makedirs('shedules', exist_ok=True)
    threading.Thread(target=get_tomorrow_date, daemon=True).start()
    fetch_tomorrow_shedule()


if __name__ == '__main__':
    main()
