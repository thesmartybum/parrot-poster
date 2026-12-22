import os, json, time, requests
IG_ID = os.environ["IG_USER_ID"].strip(); TOK = os.environ["IG_TOKEN"].strip().strip('"').strip("'")
REPO = os.environ.get("GITHUB_REPOSITORY", "thesmartybum/parrot-poster")
posted = json.load(open("posted.json"))
queue = json.load(open("queue.json")) if os.path.exists("queue.json") else []
left = [q for q in queue if q["file"] not in posted]
if not left:
    print("nothing new to post"); raise SystemExit(0)
q = left[0]; url = f"https://raw.githubusercontent.com/{REPO}/main/{q['file']}"
host = "https://graph.facebook.com/v21.0"
c = requests.post(f"{host}/{IG_ID}/media", data={"media_type": "REELS", "video_url": url, "caption": q["caption"], "access_token": TOK}, timeout=60)
print("create", c.status_code); c.raise_for_status(); cid = c.json()["id"]
for _ in range(40):
    s = requests.get(f"{host}/{cid}", params={"fields": "status_code", "access_token": TOK}, timeout=60).json()
    if s.get("status_code") == "FINISHED": break
    if s.get("status_code") == "ERROR": raise SystemExit(f"processing error: {s}")
    time.sleep(10)
p = requests.post(f"{host}/{IG_ID}/media_publish", data={"creation_id": cid, "access_token": TOK}, timeout=60)
p.raise_for_status(); print("published", q["file"], p.json())
posted.append(q["file"]); json.dump(posted, open("posted.json", "w"))
if q.get("trial"):
    try:
        t = requests.post(f"{host}/{IG_ID}/media", data={"media_type": "REELS", "video_url": url.replace(q["file"], q["trial"]), "caption": q["caption"], "trial_params": json.dumps({"graduation_strategy": "SS_PERFORMANCE"}), "access_token": TOK}, timeout=60)
        print("trial create", t.status_code, t.text[:200]); t.raise_for_status(); tid = t.json()["id"]
        for _ in range(40):
            s2 = requests.get(f"{host}/{tid}", params={"fields": "status_code", "access_token": TOK}, timeout=60).json()
            if s2.get("status_code") == "FINISHED": break
            time.sleep(10)
        tp = requests.post(f"{host}/{IG_ID}/media_publish", data={"creation_id": tid, "access_token": TOK}, timeout=60); print("trial", tp.status_code)
    except Exception as e: print("trial failed", e)
