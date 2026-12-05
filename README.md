# Kinora Odyssey Wiki

เว็บ: https://01saranyu-hub.github.io/kinora-wiki/

## สร้างเว็บในเครื่อง

```
pip install -r requirements.txt
mkdocs build --strict
python tools/check_search_index.py site
```

## ตอนอัปเกรดธีมหรือ mkdocs

การค้นหาภาษาไทยพึ่ง `hooks/thai_search.py` ซึ่งแก้โค้ดค้นหาของธีมหนึ่งจุด
หลังเปลี่ยนเวอร์ชันใน `requirements.txt` ให้รันสามคำสั่งข้างบน
ถ้าตัวตรวจ `tools/check_search_index.py` ไม่ผ่าน แปลว่าตะขอต้องปรับตามธีมใหม่ (อย่าปิดตัวตรวจ)

ตัวตรวจใช้คำตัวอย่างจากหน้าแรกและหน้าปฏิกิริยาธาตุ ถ้าแก้เนื้อหาจนคำเหล่านั้นหายไป
ให้แก้รายการ `EXPECTED` ในสคริปต์ตามด้วย
