"""Build the journal; every Markdown article becomes a page, plus an index and an RSS feed."""
import os
import re
import shutil
import sys
from datetime import date
from pathlib import Path
from string import Template
import markdown
CONTENT = Path("content")
SITE = Path("site")
PAGE = Template(Path("templates/page.html").read_text())
def site_url():
  repo = os.environ.get("GITHUB_REPOSITORY")
  if not repo:
    return "http://localhost:8000/"
  owner, name = repo.split("/")
  return f"https://{owner.lower()}.github.io/{name}/"
def load_articles():
  md = markdown.Markdown(extensions=["meta"])
  articles = []
  for path in sorted(CONTENT.glob("*.md")):
    md.reset()
    html = md.convert(path.read_text())
    meta = {key: value[0].strip('"') for key, value in md.Meta.items()}
    articles.append({
      "slug": path.stem,
      "html": html,
      "title": meta["title"],
      "date": meta["date"],
      "author": meta["author"],
      "tags": [tag.strip() for tag in meta.get("tags", "").split(",")],
    })
  return articles
  
def write_pages(articles, base):
  SITE.mkdir(exist_ok=True)
  (SITE / "images").mkdir(exist_ok=True)
  for image in (CONTENT / "images").glob("*"):
    shutil.copy(image,SITE / "images" / image.name)
  for article in articles:
    meta_line = f'{article["date"]} | {article["author"]} | {", ".join(article["tags"])}'
    body = f'<h1>{article["title"]}</h1>\n<p class="meta">{meta_line}</p>\n{article["html"]}'
    (SITE / f'{article["slug"]}.html').write_text(PAGE.substitute(base=base, title=article["title"], body=body))
  newest = sorted(articles, key=lambda a: a["date"], reverse=True)
  items = "\n".join(f'<li><a href="{a["slug"]}.html">{a["title"]}</a> <span class="meta">{a["date"]}</span></li>' for a in newest)
  (SITE / "index.html").write_text(PAGE.substitute(base=base, title="Journal", body=f"<h1>Halden Studio Journal</h1>\n<ul>\n{items}\n</ul>"))

def write_rss(articles, base):
  items = []
  for article in articles:
    published = date.fromisoformat(article["date"]).strftime("%a, %d %b %Y 00:00:00 +0000")
    items.append(f"<item><title>{article['title']}</title><link>{base}{article['slug']}.html</link>"
                 f"<guid>{base}{article['slug']}.html</guid><pubDate>{published}</pubDate></item>")
  rss = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
         f"<title>Halden Studio Journal</title><link>{base}</link>"
         "<description>Field notes from a Vermont architecture practice</description>\n"
         + "\n".join(items) + "\n</channel></rss>\n")
  (SITE / "rss.xml").write_text(rss)

def verify_links():
  broken = []
  for page in sorted(SITE.glob("*.html")):
    for href in re.findall(r'href="([^"]+)"', page.read_text()):
      if href.startswith(("http", "mailto:", "#")):
        continue
      if not (SITE / href.lstrip("/")).exists():
        broken.append(f"{page.name}: broken link to {href}")
  return broken

def main():
  base = site_url()
  articles = load_articles()
  write_pages(articles, base)
  write_rss(articles, base)
  print(f"Built {len(articles)} articles into {SITE}/")
  broken = verify_links()
  for line in broken:
    print(line)
  if broken:
    sys.exit(1)
  print("All internal links resolve")

if __name__ == "__main__":
  main()

        
    
                                
  
                                                      
                                                                  
  
