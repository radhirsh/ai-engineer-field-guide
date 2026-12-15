"""Create or update the waste-workers DEV article from waste/post.md via the Forem API (IMG/ is replaced by the GitHub raw image URL).

New articles start as a DRAFT unless --publish is given; updates never unpublish. The article id is kept in var/devto_article.json,
so re-running updates the same draft instead of creating a new one. Needs DEVTO_API_KEY in .env.
"""
import argparse, json, os, sys, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if "=" in _line and not _line.lstrip().startswith("#"):
        _k, _v = _line.split("=", 1)
        os.environ.setdefault(_k.strip(), _v.strip())
STATE = ROOT / "var" / "devto_waste.json"
RAW = "https://raw.githubusercontent.com/radhirsh/ai-engineer-field-guide/main/waste/"
TITLE = "I Threw a Broken Mirror Into the Dustbin. I Never Thought About Whose Hands Would Touch It Next. 💔"
TAGS = ["ai", "india", "socialgood", "discuss"]


def call(method, url, payload=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(payload).encode() if payload else None,
                                 headers={"api-key": os.environ["DEVTO_API_KEY"], "Content-Type": "application/json",
                                          "Accept": "application/vnd.forem.api-v1+json", "User-Agent": "field-guide-publisher"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"DEV API {e.code}: {e.read().decode(errors='replace')[:400]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--publish", action="store_true", help="publish publicly (default: draft)")
    args = ap.parse_args()
    import re
    md = (ROOT / "waste" / "post.md").read_text(encoding="utf-8")
    # skip image lines whose file is not in the repo yet (images are added as they are generated)
    md = "\n".join(l for l in md.splitlines()
                    if not (m := re.match(r"!\[[^\]]*\]\(IMG/([^)]+)\)", l)) or (ROOT / "waste" / "images" / m.group(1)).exists())
    md = re.sub(r"\n{3,}", "\n\n", md)
    body = md.replace("](IMG/", "](" + RAW + "images/")
    body = body.split("\n", 1)[1].lstrip()
    video = ROOT / "var" / "waste_video.txt"   # YouTube URL, written after upload
    if video.exists() and video.read_text().strip():
        url = video.read_text().strip()
        body = body.replace("{VIDEO}", f"[Watch the story on YouTube]({url})\n\n{{% embed {url} %}}")
    else:
        body = "\n".join(l for l in body.splitlines() if "{VIDEO}" not in l)
    article = {"title": TITLE, "body_markdown": body,
               "tags": TAGS, "main_image": RAW + "images/img01-cover.jpg",
               "description": "A broken mirror, a plate of fish bones and an elderly woman with wounded hands. One uncomfortable question about technology, responsibility and the people who clean up after us."}
    if args.publish:
        article["published"] = True
    # Without --publish the field is left out: a new article starts as a draft, and an
    # already-published one stays live (sending published=false would unpublish it).
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    if state.get("id"):
        res = call("PUT", f"https://dev.to/api/articles/{state['id']}", {"article": article})
    else:
        res = call("POST", "https://dev.to/api/articles", {"article": article})
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps({"id": res["id"], "url": res.get("url")}))
    live = bool(res.get("published") or res.get("published_at"))  # PUT responses omit "published"
    print(f"{'PUBLISHED' if live else 'DRAFT saved'}: id={res['id']} url={res.get('url')}")


if __name__ == "__main__":
    main()
