import datetime
import requests


def get_tomorrow_date():
    today_date = datetime.datetime.now()
    tomorrow_date = today_date + datetime.timedelta(days=1) + datetime.timedelta(hours=5)
    tomorrow_date = datetime.datetime.strptime(str(tomorrow_date), '%Y-%m-%d %H:%M:%S.%f').strftime('%d-%m-%Y')
    return tomorrow_date


def save_file(filepath, url):
    with requests.Session() as session:
        session.trust_env = False
        response = session.get(url, timeout=30)
        response.raise_for_status()
    with open(filepath, 'wb') as file:
        file.write(response.content)
