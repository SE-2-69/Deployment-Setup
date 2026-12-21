# ตัวสร้างเอกสาร PDF และสไลด์ (สำหรับผู้สอน)

- `docs/`: สร้าง `docs/*.pdf` และ README ของแต่ละตัวอย่าง (Python 3 + playwright + pygments, ฟอนต์ Noto Sans Thai) รัน `python3 build.py` (ทั้งหมด) หรือ `python3 build.py nestjs` (เฉพาะตัว) และ `python3 readmes.py`
- path ของ repo ตั้งไว้ใน `common.py` (ROOT) และ `readmes.py` (DS) แก้ให้ตรงกับเครื่อง
- `slides/`: สร้างสไลด์จาก template ของรายวิชา (python-pptx) ดู `make2.sh`
