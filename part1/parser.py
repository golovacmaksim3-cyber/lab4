import argparse
import csv
import re
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://en.wikipedia.org/wiki/"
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


def get_page_html(country):
    url = BASE_URL + country.replace(" ", "_")
    response = requests.get(url, headers=HEADERS, timeout=10)
    return response.text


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


def parse_infobox(html):
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table", class_="infobox")
    if not table:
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

    return city, area, population


def save_csv(rows, filename):
    with open(filename, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["country", "city", "area", "population"])
        writer.writerows(rows)


def main():
    args = parse_args()
    countries = load_countries(args.input)
    result = []

    for country in countries:
        html = get_page_html(country)
        city, area, population = parse_infobox(html)
        result.append([country, city, area, population])

    save_csv(result, args.output)


if __name__ == "__main__":
    main()