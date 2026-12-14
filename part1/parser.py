import argparse
import csv
import os
import re
import time
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://en.wikipedia.org/wiki/"
CACHE_DIR = "cache"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CountryParserLab/1.0"
}


def parse_args():
    parser = argparse.ArgumentParser(description="Парсер информации о странах с Wikipedia")
    parser.add_argument("--input", default="countries.txt", help="Файл со списком стран")
    parser.add_argument("--output", default="countries_data.csv", help="Выходной CSV-файл")
    return parser.parse_args()


def load_countries(filename):
    countries = []
    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            name = line.strip()
            if name:
                countries.append(name)
    return countries


def get_cache_path(country):
    safe_name = country.replace(" ", "_")
    return os.path.join(CACHE_DIR, f"{safe_name}.html")


def get_page_html(country):
    os.makedirs(CACHE_DIR, exist_ok=True)
    cache_path = get_cache_path(country)

    if os.path.exists(cache_path):
        with open(cache_path, "r", encoding="utf-8") as f:
            return f.read(), True

    url = BASE_URL + country.replace(" ", "_")
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
    except requests.RequestException as err:
        print(f"[Ошибка сети] {country}: {err}")
        return None, False

    if response.status_code != 200:
        print(f"[Ошибка HTTP {response.status_code}] {country}: страница не загружена")
        return None, False

    with open(cache_path, "w", encoding="utf-8") as f:
        f.write(response.text)

    return response.text, False


def extract_capital(td):
    for tag in td.find_all(["sup", "style"]):
        tag.decompose()
    for span in td.find_all("span", class_=re.compile(r"geo|coord")):
        span.decompose()

    for link in td.find_all("a"):
        href = link.get("href", "")
        text = link.get_text(strip=True)
        if text and not href.startswith("#"):
            return text

    raw = td.get_text("\n", strip=True).split("\n")[0]
    return re.sub(r"\[[^\]]*\]", "", raw).strip()


def clean_area(td):
    for tag in td.find_all(["sup", "style"]):
        tag.decompose()

    text = td.get_text(" ", strip=True)
    text = text.replace("\xa0", " ").replace("\u202f", " ")
    text = re.sub(r"\[[^\]]*\]", "", text)

    match = re.search(r"(\d[\d,.\s]*?)\s*(?:km|sq\s*km)", text, re.IGNORECASE)
    if not match:
        match = re.search(r"(\d[\d,]*(?:\.\d+)?)", text)
    if not match:
        return ""

    num = match.group(1).replace(",", "").replace(" ", "").strip(".")
    try:
        val = float(num)
        return str(int(val)) if val.is_integer() else str(val)
    except ValueError:
        return ""


def clean_population(td):
    for tag in td.find_all(["sup", "style"]):
        tag.decompose()

    text = td.get_text(" ", strip=True)
    text = text.replace("\xa0", " ").replace("\u202f", " ")
    text = re.sub(r"\[[^\]]*\]", "", text)

    word_match = re.search(r"([\d,.]+)\s*(million|billion)", text, re.IGNORECASE)
    if word_match:
        num = float(word_match.group(1).replace(",", ""))
        mult = 1_000_000 if word_match.group(2).lower() == "million" else 1_000_000_000
        return str(int(round(num * mult)))

    match = re.search(r"\d+(?:[,\s]\d{3})+", text)
    if not match:
        match = re.search(r"\d+", text)
    if not match:
        return ""

    digits = match.group(0).replace(",", "").replace(" ", "")
    return str(int(digits))


def parse_infobox(html, country):
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table", class_="infobox")
    if not table:
        print(f"[Предупреждение] {country}: не найден infobox")
        return "", "", ""

    city = ""
    area = ""
    population = ""
    section = ""

    for row in table.find_all("tr"):
        th = row.find("th")
        td = row.find("td")
        row_classes = row.get("class") or []

        if "mergedtoprow" in row_classes:
            section = ""

        if th and not td:
            header = th.get_text(" ", strip=True).lower()
            if "area" in header:
                section = "area"
            elif "population" in header:
                section = "population"
            else:
                section = ""
            continue

        if not th or not td:
            continue

        label = th.get_text(" ", strip=True).lower()

        if not city and "capital" in label:
            city = extract_capital(td)

        elif not area and ((section == "area" and "total" in label) or label.startswith("area")):
            area = clean_area(td)

        elif section == "population" and not population and "density" not in label:
            population = clean_population(td)

    if not city or not area or not population:
        print(f"[Предупреждение] {country}: часть данных не удалось извлечь")

    return city, area, population


def save_csv(rows, filename):
    with open(filename, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["country", "city", "area", "population"])
        writer.writerows(rows)


def main():
    args = parse_args()

    try:
        countries = load_countries(args.input)
    except OSError as err:
        print(f"Не удалось открыть файл {args.input}: {err}")
        return

    result = []
    for i, country in enumerate(countries):
        html, from_cache = get_page_html(country)

        if html is None:
            result.append([country, "", "", ""])
        else:
            city, area, population = parse_infobox(html, country)
            result.append([country, city, area, population])

        if not from_cache and i < len(countries) - 1:
            time.sleep(1)

    save_csv(result, args.output)
    print(f"Готово, данные сохранены в {args.output}")


if __name__ == "__main__":
    main()