from pathlib import Path

from docx import Document


path = Path(r"D:\02resoure\09code\wardrobe_user\WEB程序设计-课程报告-9-网上衣橱综合项目-1-完成版.docx")
doc = Document(path)
tables = doc.tables
text = "\n".join(p.text for p in doc.paragraphs)
cell_text = "\n".join(cell.text for table in tables for row in table.rows for cell in row.cells)
all_text = text + "\n" + cell_text

checks = [
    "2026年6月17日",
    "手机号或 10 位学号",
    "截图占位 1",
    "凌梓贺",
    "2408010217",
    "基本通过：jpg/png",
    "private boolean isValidPhoneOrStudentId",
]

print(f"exists {path.exists()} size {path.stat().st_size}")
print(f"paragraphs {len(doc.paragraphs)} tables {len(tables)}")
for item in checks:
    print(f"{item}: {'YES' if item in all_text else 'NO'}")
print(f"old public Result example: {'YES' if 'public Result register(User user)' in all_text else 'NO'}")
