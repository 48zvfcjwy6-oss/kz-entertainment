#!/usr/bin/env python3
"""posts.json 맨 앞에 글 하나를 넣는다.
사용법: python3 add_post.py <영문-짧은-이름> <제목 파일> <본문 파일> [게시시각 ISO]
게시 시각을 비우면 취리히 시간으로 다음 오전 8시."""
import datetime as D, json, re, sys
from zoneinfo import ZoneInfo

slug, tf, bf = sys.argv[1:4]
now = D.datetime.now(ZoneInfo("Europe/Zurich"))
if len(sys.argv) > 4:
    at = D.datetime.fromisoformat(sys.argv[4])
else:
    at = now.replace(hour=8, minute=0, second=0, microsecond=0)
    if at <= now:
        at += D.timedelta(days=1)
title = open(tf, encoding="utf-8").read().strip()
body = open(bf, encoding="utf-8").read().strip()
data = json.load(open("posts.json", encoding="utf-8"))
err = []
if not re.fullmatch(r"[a-z0-9-]{1,40}", slug): err.append("이름은 영문 소문자·숫자·- 40자 이내")
if not title or "\n" in title or len(title) > 100: err.append("제목은 한 줄, 100자 이내")
if not 800 <= len(body) <= 4900: err.append(f"본문은 800~4900자 (지금 {len(body)}자)")
if "[[" in title + body or re.search(r"^#|\*\*", body, re.M): err.append("[[ ]], #, ** 는 쓸 수 없음")
if body.startswith(title): err.append("본문에 제목이 다시 들어 있음")
if len(set(re.findall(r"https://\S+", body))) < 3: err.append("출처 링크가 3개 이상 필요")
if any(p["title"].strip() == title for p in data["posts"]): err.append("같은 제목이 이미 있음")
if at.tzinfo is None: err.append("게시 시각에 시간대가 필요")
pid = f"ent-{at:%Y%m%d}-{slug}"
if any(p["id"] == pid for p in data["posts"]): err.append("같은 id가 이미 있음")
if err:
    sys.exit("넣지 않음:\n- " + "\n- ".join(err))
data["posts"] = ([{"id": pid, "at": at.isoformat(), "title": title, "body": body}] + data["posts"])[:60]
json.dump(data, open("posts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("넣음:", pid, at.isoformat(), len(body), "자")
