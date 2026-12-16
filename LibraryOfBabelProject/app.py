from flask import Flask, render_template, request, send_from_directory
from urllib.parse import quote
import csv
import os
import requests

app = Flask(__name__, template_folder=".")

HEADERS = {"User-Agent": "BabelBookSearch/1.0 (student project)"}


def get_wikipedia_info(title, author):
    # Turn "Hawking, Stephen" into "Stephen Hawking" for better matches
    if "," in author:
        last, first = [part.strip() for part in author.split(",", 1)]
        author = f"{first} {last}"

    try:
        search = requests.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "list": "search",
                "srsearch": f"{title} {author} book",
                "format": "json",
                "srlimit": 1,
            },
            headers=HEADERS,
            timeout=5,
        ).json()

        hits = search["query"]["search"]
        if not hits:
            return None

        page_title = hits[0]["title"].replace(" ", "_")
        summary = requests.get(
            "https://en.wikipedia.org/api/rest_v1/page/summary/" + quote(page_title),
            headers=HEADERS,
            timeout=5,
        ).json()

        return {
            "title": summary.get("title"),
            "extract": summary.get("extract"),
            "url": summary.get("content_urls", {}).get("desktop", {}).get("page"),
            "thumbnail": summary.get("thumbnail", {}).get("source"),
        }
    except (requests.RequestException, KeyError, ValueError):
        return None


def search_books(query):
    results = []
    if not query or not os.path.exists("books.csv"):
        return results

    query = query.strip().lower()
    with open("books.csv", mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            title = row.get("Title", row.get("title", ""))
            author = row.get("Author", row.get("author", ""))

            if query in title.lower() or query in author.lower():
                row["wiki"] = get_wikipedia_info(title, author)
                row["wiki_search"] = "https://en.wikipedia.org/w/index.php?search=" + quote(f"{title} {author}")
                results.append(row)
    return results


@app.route("/", methods=["GET"])
def index():
    query = request.args.get("q", "")
    results = search_books(query)
    return render_template("index.html", query=query, results=results)


# Serves babel.css and other files from the project folder
@app.route("/<path:filename>")
def serve_static(filename):
    if filename in ("index.html", "app.py", "books.csv"):
        return "Not found", 404
    return send_from_directory(".", filename)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
    
    # python app.py USE THAT WHEN TESTING 