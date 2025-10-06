import requests
from bs4 import BeautifulSoup
import re


url = 'https://school-200.ru'
page = requests.get(url)
soup = BeautifulSoup(page.text, 'html.parser')
all_a = soup.findAll('a')
url = url + all_a[98].get('href')
print(url)
# match = re.search(r"\d{2}-\d{2}-\d{4}", url)
# date = match.group(0)
