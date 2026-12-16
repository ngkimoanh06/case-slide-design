# case-slide-design

Skill cho Claude: đưa nội dung giải case có sẵn, nhận lại bộ slide `.pptx` sửa được trong PowerPoint. Có bố cục riêng cho case marketing, logistics, ESG, chiến lược, tài chính. Đề không giới hạn thì mỗi slide một ý; đề giới hạn thì tự gộp bằng `--limit`.

| | |
|---|---|
| **Marketing**<br>![Marketing](gallery/marketing-genz/05.jpg) | **Marketing**<br>![Marketing](gallery/marketing-ca-phe/04.jpg) |
| **Logistics**<br>![Logistics](gallery/logistics-cang/03.jpg) | **ESG**<br>![ESG](gallery/esg/02.jpg) |
| **Chiến lược**<br>![Chiến lược](gallery/chien-luoc/04.jpg) | **Tài chính**<br>![Tài chính](gallery/tai-chinh/03.jpg) |
| **Sản phẩm số**<br>![Sản phẩm số](gallery/san-pham-so/03.jpg) | **Nhân sự**<br>![Nhân sự](gallery/nhan-su/04.jpg) |

Xem đủ 43 slide của 10 deck: [GALLERY.md](GALLERY.md). So sánh 7 kiểu trên cùng một nội dung: [styles.jpg](skills/case-slide-design/examples/styles.jpg).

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

Font mặc định là Montserrat cho mọi kiểu, tải ở [Google Fonts](https://fonts.google.com). Đổi bộ font bằng `--font` hoặc `"fonts"` trong JSON: `montserrat`, `be-vietnam`, `lexend`, `playfair`, `anton`, `segoe`, `arial`, hoặc tên font của bạn. Máy chiếu không có font thì nhúng vào file: PowerPoint → File → Options → Save → Embed fonts in the file.

## Dùng

Gửi nội dung rồi nói, ví dụ:

> Des slide giải case từ file noidung.docx, thương hiệu Closeup, kiểu neon, tối đa 15 slide.

Tự chạy không cần Claude:

```
cd skills/case-slide-design
python scripts/build_deck.py examples/case-logistics.json logistics.pptx
python scripts/build_deck.py examples/case-logistics.json logistics-8.pptx --limit 8
python scripts/qa_deck.py logistics-8.pptx --out qa
```

## Có gì

- `SKILL.md`: quy trình, cách chọn kiểu, cách phân việc cho model rẻ hơn
- `references/design-rules.md`: quy tắc thiết kế, nội dung nào dùng layout nào
- `references/case-types.md`: mạch bài và bố cục theo loại case
- `references/spec.md`: cấu trúc file nội dung
- `scripts/`: `build_deck.py` dựng slide, `qa_deck.py` soát lỗi và xuất ảnh
- `examples/`: mười deck mẫu theo loại case và hai deck trưng layout; thương hiệu và số liệu đều là giả định

Repo không chứa slide của các đội khác hay tài liệu cá nhân.
