"""ตรวจหลัง `mkdocs build` ว่าการค้นหาภาษาไทยยังใช้ได้ (ผลงานของ hooks/thai_search.py)

วิธีใช้: python tools/check_search_index.py [โฟลเดอร์เว็บ ปกติคือ site]
ออกด้วยรหัส 0 = ผ่าน, 1 = ไม่ผ่าน
"""
import json
import re
import sys
from pathlib import Path

# หน้าไทยที่รู้ว่ามีเนื้อหาไทย และคำที่ต้องค้นเจอในหน้านั้น
# ถ้าแก้เนื้อหาจนคำเหล่านี้หายไปจากหน้า ให้แก้รายการนี้ตามด้วย
EXPECTED = {
    "element-reactions.html": ["สถานะ", "วินาที", "เกราะ"],
    "index.html": ["กล้อง", "ธาตุ"],
}
# ต้องตรงกับ HAN_ONLY และ HAN_AND_THAI ใน hooks/thai_search.py
WORKER_BEFORE = r'new RegExp("\\p{sc=Han}+","gu")'
WORKER_AFTER = r'new RegExp("[\\p{sc=Han}\\p{sc=Thai}]+","gu")'
ZWSP = "\u200b"
SEGMENTED = re.compile("[\u0e00-\u0e7f]\u200b[\u0e00-\u0e7f]")


def check_index(site, errors):
    path = site / "search" / "search_index.json"
    if not path.is_file():
        errors.append(f"ไม่พบไฟล์ดัชนีค้นหา: {path}")
        return
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        separator = data["config"]["separator"]
        splitter = re.compile(separator)
        docs = [(d["location"].split("#")[0], d["title"] + " " + d["text"]) for d in data["docs"]]
    except (OSError, ValueError, KeyError, TypeError, re.error) as e:
        errors.append(f"อ่านไฟล์ดัชนีค้นหาไม่ได้หรือรูปแบบเปลี่ยน: {path} ({type(e).__name__}: {e})")
        return

    if r"\u200b" not in separator and ZWSP not in separator:
        errors.append(f"ตัวคั่นคำค้น (search.separator ใน mkdocs.yml) ไม่มี \\u200b: {separator}")

    for page, words in EXPECTED.items():
        text = " ".join(t for location, t in docs if location == page)
        if not text:
            errors.append(f"ดัชนีค้นหาไม่มีหน้า {page}")
            continue
        if not SEGMENTED.search(text):
            errors.append(f"ข้อความไทยในหน้า {page} ยังไม่ถูกตัดคำ (ตะขอ hooks/thai_search.py ไม่ได้ทำงาน)")
        tokens = splitter.split(re.sub(r"<[^>]+>", " ", text))
        for word in words:
            if not any(token.startswith(word) for token in tokens):
                errors.append(f"ค้นคำว่า \"{word}\" ในหน้า {page} จะไม่เจอ (ไม่มีคำนี้ในดัชนี)")


def check_worker(site, errors):
    folder = site / "assets" / "javascripts" / "workers"
    workers = sorted(folder.glob("search.*.min.js"))
    if not workers:
        errors.append(f"ไม่พบไฟล์โค้ดค้นหาของธีม (search.*.min.js) ใน {folder}")
        return
    for worker in workers:
        code = worker.read_text(encoding="utf-8", errors="replace")
        if WORKER_AFTER not in code or WORKER_BEFORE in code:
            errors.append(f"โค้ดค้นหาของธีมยังไม่ถูกแก้ให้ตัดคำค้นภาษาไทย: {worker.name}")


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    site = Path(sys.argv[1] if len(sys.argv) > 1 else "site")
    errors = []
    check_index(site, errors)
    check_worker(site, errors)
    if errors:
        print("ตรวจค้นหาภาษาไทย: ไม่ผ่าน", file=sys.stderr)
        for message in errors:
            print(f"  - {message}", file=sys.stderr)
        print("ดูวิธีแก้ใน README.md", file=sys.stderr)
        return 1
    count = sum(len(words) for words in EXPECTED.values())
    print(f"ตรวจค้นหาภาษาไทย: ผ่าน (หน้า {len(EXPECTED)} หน้า, คำตัวอย่าง {count} คำ, โค้ดค้นหาของธีมถูกแก้แล้ว)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
