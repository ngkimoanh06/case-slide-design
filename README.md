# case-slide-design

Skill cho Claude: đưa nội dung giải case có sẵn, nhận lại bộ slide `.pptx` sửa được trong PowerPoint. Mặc định làm slide đặc nội dung, 3–5 khối mỗi slide, hợp với giới hạn 10–15 slide của vòng nộp bài.

![Năm kiểu: tabs, editorial, neon, brand, header](skills/case-slide-design/examples/styles.jpg)

## Cài

Trong Claude Code:

```
/plugin marketplace add ngkimoanh06/case-slide-design
/plugin install case-slide-design@case-slide-design
```

Hoặc chép thư mục `skills/case-slide-design` vào `~/.claude/skills/`.

Cài thư viện Python một lần:

```
pip install -r skills/case-slide-design/scripts/requirements.txt
```

Font: Montserrat, Dancing Script và Anton (cho kiểu `neon`), tải ở [Google Fonts](https://fonts.google.com). Máy chiếu không có font thì nhúng vào file: PowerPoint → File → Options → Save → Embed fonts in the file.

## Dùng

Gửi nội dung rồi nói, ví dụ:

> Des slide giải case từ file noidung.docx, thương hiệu Closeup, kiểu neon, tối đa 15 slide.

Tự chạy không cần Claude:

```
cd skills/case-slide-design
python scripts/build_deck.py examples/demo.json demo.pptx
python scripts/qa_deck.py demo.pptx --out qa
```

## Có gì

- `SKILL.md`: quy trình, cách chọn kiểu, cách phân việc cho model rẻ hơn
- `references/design-rules.md`: quy tắc thiết kế, nội dung nào dùng layout nào
- `references/spec.md`: cấu trúc file nội dung
- `scripts/`: `build_deck.py` dựng slide, `qa_deck.py` soát lỗi và xuất ảnh
- `examples/`: một deck mẫu 10 slide và hai deck trưng layout; thương hiệu và số liệu đều là giả định

Repo không chứa slide của các đội khác hay tài liệu cá nhân.
