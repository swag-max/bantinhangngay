"""Lấy tin từ RSS, (tùy chọn) nhờ Claude tóm tắt, ghi ra news.json. Chỉ dùng thư viện chuẩn."""
import json, os, re, html, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

VN = timezone(timedelta(hours=7))
PER_SOURCE = 1          # số tin lấy từ mỗi báo cho mỗi chủ đề
KEEP_DAYS = 7           # số ngày lưu lại
MODEL = "claude-haiku-5-5"

FEEDS = {
    "Thời sự": [
        ("VnExpress", "https://vnexpress.net/rss/thoi-su.rss"),
        ("Tuổi Trẻ", "https://tuoitre.vn/rss/thoi-su.rss"),
        ("Thanh Niên", "https://thanhnien.vn/rss/thoi-su.rss"),
        ("Dân Trí", "https://dantri.com.vn/rss/xa-hoi.rss"),
        ("VietnamPlus", "https://www.vietnamplus.vn/rss/xahoi-314.rss"),
    ],
    "Thế giới": [
        ("VnExpress", "https://vnexpress.net/rss/the-gioi.rss"),
        ("Tuổi Trẻ", "https://tuoitre.vn/rss/the-gioi.rss"),
        ("Thanh Niên", "https://thanhnien.vn/rss/the-gioi.rss"),
        ("Dân Trí", "https://dantri.com.vn/rss/the-gioi.rss"),
        ("VietnamPlus", "https://www.vietnamplus.vn/rss/thegioi-209.rss"),
    ],
    "Kinh tế": [
        ("VnExpress", "https://vnexpress.net/rss/kinh-doanh.rss"),
        ("Tuổi Trẻ", "https://tuoitre.vn/rss/kinh-doanh.rss"),
        ("Thanh Niên", "https://thanhnien.vn/rss/tai-chinh-kinh-doanh.rss"),
        ("Dân Trí", "https://dantri.com.vn/rss/kinh-doanh.rss"),
        ("VietnamPlus", "https://www.vietnamplus.vn/rss/kinhte-311.rss"),
    ],
    "Công nghệ": [
        ("VnExpress", "https://vnexpress.net/rss/so-hoa.rss"),
        ("Tuổi Trẻ", "https://tuoitre.vn/rss/nhip-song-so.rss"),
        ("Thanh Niên", "https://thanhnien.vn/rss/cong-nghe.rss"),
        ("Dân Trí", "https://dantri.com.vn/rss/suc-manh-so.rss"),
        ("VietnamPlus", "https://www.vietnamplus.vn/rss/congnghe-212.rss"),
    ],
    "Thể thao": [
        ("VnExpress", "https://vnexpress.net/rss/the-thao.rss"),
        ("Tuổi Trẻ", "https://tuoitre.vn/rss/the-thao.rss"),
        ("Thanh Niên", "https://thanhnien.vn/rss/the-thao.rss"),
        ("Dân Trí", "https://dantri.com.vn/rss/the-thao.rss"),
        ("VietnamPlus", "https://www.vietnamplus.vn/rss/thethao-214.rss"),
    ],
}

def clean(t):
    t = html.unescape(re.sub(r"<[^>]+>", " ", t or ""))
    t = re.sub(r"\s+", " ", t).strip()
    return t[:240]

def read_feed(source, url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (daily-news-bot)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        root = ET.fromstring(r.read())
    out = []
    for it in root.iter("item"):
        title = clean(it.findtext("title"))
        link = (it.findtext("link") or "").strip()
        if title and link.startswith("https://"):
            out.append({"source": source, "title": title, "url": link,
                        "summary": clean(it.findtext("description"))})
        if len(out) >= PER_SOURCE:
            break
    return out

def ai_summarize(items):
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        return None, {}
    lines = "\n".join(f"{i}. [{x['topic']}] {x['title']} — {x['summary']}" for i, x in enumerate(items))
    prompt = ("Bạn là biên tập viên bản tin buổi sáng. Dưới đây là các tin hôm nay.\n"
              "Hãy viết bằng tiếng Việt, trung lập, bằng lời của bạn (không chép nguyên văn):\n"
              "- overview: 2-3 câu điểm nhanh trong ngày\n"
              "- summaries: tóm tắt mỗi tin 1-2 câu, khóa là số thứ tự\n"
              'Chỉ trả về JSON dạng {"overview":"...","summaries":{"0":"...","1":"..."}}\n\n' + lines)
    body = json.dumps({"model": MODEL, "max_tokens": 6000,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, headers={
        "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            text = json.load(r)["content"][0]["text"]
        data = json.loads(text[text.index("{"): text.rindex("}") + 1])
        return data.get("overview"), data.get("summaries", {})
    except Exception as e:
        print("Bỏ qua bước AI tóm tắt:", e)
        return None, {}

def main():
    items = []
    for topic, feeds in FEEDS.items():
        for source, url in feeds:
            try:
                for x in read_feed(source, url):
                    x["topic"] = topic
                    items.append(x)
            except Exception as e:
                print(f"Lỗi {source}/{topic}: {e}")
    if not items:
        raise SystemExit("Không lấy được tin nào, giữ nguyên news.json cũ.")

    overview, sums = ai_summarize(items)
    for i, x in enumerate(items):
        if sums.get(str(i)):
            x["summary"] = sums[str(i)]

    now = datetime.now(VN)
    day = {"date": now.strftime("%Y-%m-%d"), "updated": now.strftime("%H:%M"),
           "ai": overview is not None, "overview": overview or "", "items": items}
    try:
        old = json.load(open("news.json", encoding="utf-8")).get("days", [])
    except Exception:
        old = []
    days = ([day] + [d for d in old if d.get("date") != day["date"]])[:KEEP_DAYS]
    with open("news.json", "w", encoding="utf-8") as f:
        json.dump({"days": days}, f, ensure_ascii=False, indent=1)
    print(f"Đã lưu {len(items)} tin, AI: {day['ai']}")

if __name__ == "__main__":
    main()
