import os, json, time, glob, random, urllib.parse, requests
IG_ID = os.environ["IG_USER_ID"].strip(); TOK = os.environ["IG_TOKEN"].strip().strip('"').strip("'")
REPO = os.environ.get("GITHUB_REPOSITORY", "thesmartybum/parrot-poster")
posted = json.load(open("posted.json")) if os.path.exists("posted.json") else []
caps = json.load(open("captions.json")) if os.path.exists("captions.json") else {}
vids = sorted(f for f in glob.glob("*.mp4") + glob.glob("*.MP4") + glob.glob("*.mov") + glob.glob("*.MOV") if f not in posted)
if not vids:
    print("nothing new to post"); raise SystemExit(0)
f = vids[0]; url = f"https://raw.githubusercontent.com/{REPO}/main/{urllib.parse.quote(f)}"
TAGS = "\n\n#parrot #parrotsofinstagram #funnyparrot #petparrot #macaw"
DEF = ["Mi an Daddy again 😂🦜\n\nDoes your bird do this? 👇", "Daddy nuh ready fi dis 😂\n\nTag a parrot owner 👇",
       "Every parrot owner know dis 😂🦜\n\nDoes yours do it too? 👇", "Mi nah apologise 😤🦜\n\nIs your bird this cheeky? 👇"]
cap = caps.get(f) or (DEF[len(posted) % len(DEF)] + "\nFollow for a new story every day 🦜" + TAGS)
host = "https://graph.facebook.com/v21.0"
cover = f"covers/{os.path.splitext(f)[0]}.jpg"
base = {"media_type": "REELS", "video_url": url, "caption": cap, "access_token": TOK}
tries = ([{**base, "cover_url": f"https://raw.githubusercontent.com/{REPO}/main/{cover}"}] if os.path.exists(cover) else []) + [base]
def ready(data):
    """make the reel; returns its id, or None so the next try runs without the cover"""
    c = requests.post(f"{host}/{IG_ID}/media", data=data, timeout=60); print("create", f, c.status_code)
    if not c.ok: print(c.text); return None
    cid = c.json()["id"]
    for _ in range(60):
        s = requests.get(f"{host}/{cid}", params={"fields": "status_code", "access_token": TOK}, timeout=60).json()
        if s.get("status_code") == "FINISHED": return cid
        if s.get("status_code") == "ERROR": print("processing error", s); return None
        time.sleep(10)
    return None
cid = None
for data in tries:
    cid = ready(data)
    if cid: print("cover used:", "cover_url" in data); break
if not cid: raise SystemExit("could not make the reel")
p = requests.post(f"{host}/{IG_ID}/media_publish", data={"creation_id": cid, "access_token": TOK}, timeout=60)
p.raise_for_status(); print("published", f, p.json())
posted.append(f); json.dump(posted, open("posted.json", "w"))
