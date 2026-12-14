import csv
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://en.wikipedia.org/wiki/"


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
    response = requests.get(url)
    return response.text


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
            link = td.find("a")
            city = link.get_text(strip=True) if link else td.get_text(" ", strip=True)

        elif section == "area" and not area and "total" in label:
            area = td.get_text(" ", strip=True)

        elif section == "population" and not population and "density" not in label:
            population = td.get_text(" ", strip=True)

    return city, area, population


def save_csv(rows, filename):
    with open(filename, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["country", "city", "area", "population"])
        writer.writerows(rows)


def main():
    countries = load_countries("countries.txt")
    result = []

    for country in countries:
        html = get_page_html(country)
        city, area, population = parse_infobox(html)
        result.append([country, city, area, population])

    save_csv(result, "countries_data.csv")


if __name__ == "__main__":
    main()