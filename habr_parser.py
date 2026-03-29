import requests
from bs4 import BeautifulSoup
from datetime import datetime
import os


def logger(path):


    def __logger(old_function):
        def new_function(*args, **kwargs):
            call_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            args_str = ', '.join(map(str, args))
            kwargs_str = ', '.join(f"{k}={v}" for k, v in kwargs.items())

            if args_str and kwargs_str:
                all_args = f"{args_str}, {kwargs_str}"
            elif args_str:
                all_args = args_str
            elif kwargs_str:
                all_args = kwargs_str
            else:
                all_args = ''

            result = old_function(*args, **kwargs)

            log_entry = f"{call_time} - {old_function.__name__}({all_args}) -> {result}\n"

            with open(path, 'a', encoding='utf-8') as f:
                f.write(log_entry)

            return result

        return new_function

    return __logger


@logger('habr_parser.log')
def fetch_page(url):

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.text


@logger('habr_parser.log')
def parse_articles(html):

    soup = BeautifulSoup(html, 'html.parser')
    articles = soup.find_all('article')
    return articles


@logger('habr_parser.log')
def check_article(article, keywords):
    """Проверяет, есть ли в статье ключевые слова"""
    preview = article.find('div', class_='tm-article-body')
    if not preview:
        preview = article.find('div', class_='article-formatted-body')

    if preview:
        text = preview.get_text(strip=True).lower()
    else:
        title_tag = article.find('h2')
        if title_tag:
            text = title_tag.get_text(strip=True).lower()
        else:
            return False

    return any(keyword.lower() in text for keyword in keywords)


@logger('habr_parser.log')
def get_article_info(article):
    """Извлекает дату, заголовок и ссылку статьи"""
    title_tag = article.find('h2')
    if not title_tag:
        return None, None, None

    title = title_tag.get_text(strip=True)

    link_tag = title_tag.find('a')
    if link_tag and link_tag.get('href'):
        link = "https://habr.com" + link_tag['href']
    else:
        link = None

    time_tag = article.find('time')
    if time_tag and time_tag.get('datetime'):
        date = time_tag['datetime'].split('T')[0]
    else:
        date = "дата не указана"

    return date, title, link


def main():
    KEYWORDS = ['дизайн', 'фото', 'web', 'python']
    URL = "https://habr.com/ru/articles/"

    print("Загружаем страницу...")
    html = fetch_page(URL)

    print("Ищем статьи...")
    articles = parse_articles(html)

    print(f"Найдено статей: {len(articles)}")
    print("\n=== Статьи с ключевыми словами ===\n")

    found_count = 0
    for article in articles:
        if check_article(article, KEYWORDS):
            date, title, link = get_article_info(article)
            if title and link:
                print(f"{date} - {title} - {link}")
                found_count += 1

    print(f"\nНайдено статей с ключевыми словами: {found_count}")


if __name__ == "__main__":
    main()
    print("\n Логи записаны в habr_parser.log")