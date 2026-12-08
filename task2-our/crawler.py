import os
import time
import shutil
import requests
from bs4 import BeautifulSoup
from urllib.parse import urldefrag, urljoin
from whoosh.analysis import StemmingAnalyzer
from whoosh.index import create_in
from whoosh.fields import ID, Schema, TEXT


# where to start crawling
root = "https://en.wikipedia.org/wiki/Cognitive_science"
allowed_prefix = "https://en.wikipedia.org/wiki/"

agenda = [root]   # what to crawl next
visited = set()   # does not crawl what already was crawled

# unique -> no urls multiple times, stored -> readable, analyzer -> changing words to their root form
schema = Schema(
    title=TEXT(stored=True, analyzer=StemmingAnalyzer()), 
    content=TEXT(stored=True, analyzer=StemmingAnalyzer()), 
    url=ID(stored=True, unique=True),
)

# recreating a clean index directory
if os.path.exists("indexdir"):
    shutil.rmtree("indexdir", ignore_errors=True)
if not os.path.exists("indexdir"):
    os.makedirs("indexdir")

# creating a woosh index in the index directory
    ix = create_in("indexdir", schema)
    writer = ix.writer()

# limiting and counting crawled pages
max_pages = 50
pages_crawled = 0

while agenda and pages_crawled < max_pages:
    url = agenda.pop(0)   # bfs instead of dfs

    # checking if we have already crawled this URL
    if url in visited:
        continue
    visited.add(url)

    # getting the page
    r = requests.get(
        url,
        headers={"User-Agent": "AIWebPageCheck/1.0"},
        timeout=15,
    )

    # checking the status code and skipping if not 200 OK or if it's not an HTML page
    print("Get", r.status_code, r.url)
    if r.status_code != 200 or "text/html" not in r.headers.get("Content-Type", "").lower():
        continue

    pages_crawled += 1

    # parsing the page and finding all links
    soup = BeautifulSoup(r.content, "html.parser")

    # getting title text and teaser
    title = soup.title.get_text() if soup.title else ""#
    teaser = soup.find_all("p")
    text_list = []
    for p in teaser:
        text_list.append(p.get_text())

    # joining all teaser paragraphs into one string and adding it to the index writer
    content = " ".join(text_list)
    writer.add_document(
        title=title,
        content=content,
        url=r.url,
    )


    for link in soup.select("a[href]"):
        # get the absolute URL of the link, and remove any fragment (the part after #)
        target, _ = urldefrag(urljoin(r.url, link["href"]))
        if target.startswith(allowed_prefix):
            article_name = target[len(allowed_prefix):] 
            if ":" not in article_name and target not in visited:
                agenda.append(target)

try:
    writer.commit() 
except PermissionError:   # works around Error from windowsystem
    time.sleep(0.5)
    try:
        # deletes MAIN.tmp and tells python no to crash if folder doesn't exist
        shutil.rmtree("indexdir/MAIN.tmp", ignore_errors=True)
        writer.commit()
    except Exception:
        pass
