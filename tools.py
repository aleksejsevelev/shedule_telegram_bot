import requests
import json
from bs4 import BeautifulSoup
from urllib.parse import urljoin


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
            "text": link_text if link_text else "Нет текста",
            "url": absolute_url,
            "type": "внешняя" if not absolute_url.startswith(url) else "внутренняя"
        }
    result = json.dumps(data, ensure_ascii=False, indent=2)
    result = json.loads(result)
    return result["links"]["—_5-11_классы_—"]['url']
