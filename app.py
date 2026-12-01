from flask import Flask, render_template, request, send_from_directory
import csv
import os

app = Flask(__name__, template_folder=".")

def search_books(query):
    results = []
    if not query or not os.path.exists("books.csv"):
        return results

    query = query.strip().lower()
    with open("books.csv", mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            title = row.get("Title", row.get("title", "")).lower()
            author = row.get("Author", row.get("author", "")).lower()
            
            if query in title or query in author:
                results.append(row)
    return results

@app.route("/", methods=["GET"])
def index():
    query = request.args.get("q", "")
    results = search_books(query)
    return render_template("index.html", query=query, results=results)

# This route catches requests for CSS, images, or other files and serves them from your folder
@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

if __name__ == "__main__":
    app.run(debug=True, port=5000)