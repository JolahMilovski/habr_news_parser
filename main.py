import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
import time

# Список URL для парсинга
urls = [
    "https://habr.com/ru/articles/",
    "https://habr.com/ru/news/"
]

ua = UserAgent()

def get_url_html(url: str):
    result = requests.get(url, headers={"User-Agent": ua.random}, timeout=10)
    result.raise_for_status()
    return result.text

def get_soup(html_text: str) -> BeautifulSoup:
    return BeautifulSoup(html_text, "lxml")

def get_needed_habr_posts_from_page(soup: BeautifulSoup, page_num: int, base_url: str) -> list[dict]:
    """Парсит заголовки и ссылки с одной страницы, возвращает список словарей."""
    all_articles_soup = soup.find_all("a", class_="tm-title__link")
    articles_data = []

    for article_soup in all_articles_soup:
        # Получаем заголовок
        span = article_soup.find("span")
        if span is not None:
            title = span.text.strip()
        else:
            title = article_soup.get_text(strip=True)

        # Получаем относительную ссылку и формируем полную
        href = article_soup.get("href")

        if href is not None:
            href_str = str(href)
            if href_str.startswith("/"):
                full_url = f"https://habr.com{href_str}"
            else:
                full_url = href_str
        else:
            full_url = "Ссылка не найдена"

        if title:
            articles_data.append({
                'title': title,
                'url': full_url
            })

    return articles_data

def parse_multiple_pages(base_url: str, num_pages: int) -> list[str]:
    """Парсит заданное количество страниц и собирает все статьи без дубликатов."""
    seen_urls = set()  # Хеш‑таблица для отслеживания уникальных URL
    all_articles = []

    for page in range(1, num_pages + 1):
        try:
            # Формируем URL для текущей страницы
            if page == 1:
                url = base_url
            else:
                url = f"{base_url}?page={page}"

            html = get_url_html(url)
            soup = get_soup(html)
            articles = get_needed_habr_posts_from_page(soup, page, base_url)

            # Фильтруем дубликаты: добавляем только статьи с новыми URL
            for article in articles:
                article_url = article['url']
                if article_url not in seen_urls:
                    seen_urls.add(article_url)
                    # Форматируем запись как гиперссылку: [Заголовок](URL)
                    link_entry = f"[{article['title']}]({article_url})"
                    all_articles.append(link_entry)

        except requests.exceptions.RequestException as e:
            print(f"Ошибка при парсинге страницы {page} ({base_url}): {e}")
            continue
        except Exception as e:
            print(f"Неожиданная ошибка на странице {page} ({base_url}): {e}")
            continue

        time.sleep(1)  # Задержка в 1 секунду перед переходом на следующую страницу

    return all_articles

def main():
    # Собираем все статьи со всех URL
    all_results = []
    for url in urls:
        print(f"Парсим URL: {url}")
        articles = parse_multiple_pages(url, num_pages=5)  # Парсим по 5 страниц для каждого URL
        all_results.extend(articles)

    # Записываем результаты в файл
    try:
        with open("new.txt", "w", encoding="utf-8") as f:
            for article_link in all_results:
                f.write(article_link + "\n" + "\n")
        print(f"Успешно сохранено {len(all_results)} уникальных статей в файл new.txt")
    except Exception as e:
        print(f"Ошибка при записи в файл: {e}")

if __name__ == "__main__":
    main()
