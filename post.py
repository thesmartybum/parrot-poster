import os, json, time, requests
IG_ID = os.environ["IG_USER_ID"]; TOK = os.environ["IG_TOKEN"]; TOK = TOK.strip().strip('"').strip("'"); IG_ID = IG_ID.strip(); print("token length", len(TOK), "starts", TOK[:2])
REPO = os.environ.get("GITHUB_REPOSITORY", "thesmartybum/parrot-poster")
caps = json.load(open("captions.json")); posted = json.load(open("posted.json"))
ORDER = [8, 9, 10, 11, 12, 13, 14, 15]
left = [v for v in ORDER if v not in posted]
if not left: raise SystemExit("all videos posted")
v = left[0]; n = v - 1
url = f"https://raw.githubusercontent.com/{REPO}/main/videos/{v:02d}.mp4"
for host in ("https://graph.instagram.com/v21.0", "https://graph.facebook.com/v21.0"):
    c = requests.post(f"{host}/{IG_ID}/media", data={"media_type": "REELS", "video_url": url, "caption": caps[n], "access_token": TOK}, timeout=60)
    if c.ok: break
    print(host, c.status_code, c.text)
c.raise_for_status(); cid = c.json()["id"]
for _ in range(40):
    s = requests.get(f"{host}/{cid}", params={"fields": "status_code", "access_token": TOK}, timeout=60).json()
    if s.get("status_code") == "FINISHED": break
    if s.get("status_code") == "ERROR": raise SystemExit(f"processing error: {s}")
    time.sleep(10)
p = requests.post(f"{host}/{IG_ID}/media_publish", data={"creation_id": cid, "access_token": TOK}, timeout=60)
p.raise_for_status(); print("published", v, p.json())
posted.append(v); json.dump(posted, open("posted.json", "w"))
try:
    t = requests.post(f"{host}/{IG_ID}/media", data={"media_type": "REELS", "video_url": url.replace(f"{v:02d}.mp4", f"t{v:02d}.mp4"), "caption": caps[n], "trial_params": json.dumps({"graduation_strategy": "SS_PERFORMANCE"}), "access_token": TOK}, timeout=60)
    print("trial create", t.status_code, t.text)
    t.raise_for_status(); tid = t.json()["id"]
    for _ in range(40):
        s2 = requests.get(f"{host}/{tid}", params={"fields": "status_code", "access_token": TOK}, timeout=60).json()
        if s2.get("status_code") == "FINISHED": break
        if s2.get("status_code") == "ERROR": raise RuntimeError(s2)
        time.sleep(10)
    tp = requests.post(f"{host}/{IG_ID}/media_publish", data={"creation_id": tid, "access_token": TOK}, timeout=60)
    print("trial", tp.status_code, tp.text)
except Exception as e:
    print("trial failed", e)
