---
name: case-slide-design
description: Dựng slide giải case (.pptx sửa được trong PowerPoint) từ nội dung đã có sẵn, theo cách bố cục của các deck thi case đăng trên LinkedIn. Có bố cục riêng cho case marketing, chiến lược, ESG, logistics và vận hành, tài chính; tự gộp hoặc giãn theo giới hạn slide. Dùng khi người dùng đã có nội dung và nhờ "des slide", "làm slide giải case", "dựng proposal", "slide thi case competition", "slide marketing proposal, IMC plan", "slide case ESG, logistics, supply chain, chiến lược", "gộp còn 10 slide", hoặc gửi bài viết, docx, ghi chú và muốn biến thành slide.
---

# Case Slide Design

Đầu vào là nội dung đã có. Đầu ra là file `.pptx` với chữ, bảng và biểu đồ đều sửa được. Số khối mỗi slide đi theo giới hạn của đề: bị giới hạn thì gộp, không giới hạn thì giãn ra. Việc của skill là chọn cách trình bày; không tự thêm số liệu, không đổi ý của người viết.

`<skill>` bên dưới là thư mục chứa file này.

## Quy trình

1. **Đọc nội dung và brief.** Cần biết: loại case, thương hiệu, nộp file hay thuyết trình, **giới hạn số slide**. Chỉ hỏi khi thiếu thứ làm thay đổi cách dựng, và hỏi gộp một lần. Không ai trả lời thì tự chọn rồi ghi lại đã chọn gì.
2. **Nhận loại case** rồi mở [references/case-types.md](references/case-types.md) lấy mạch bài và bố cục hợp loại đó. Đừng ép case ESG hay logistics vào khung marketing. Chọn kiểu theo bảng dưới. **Font:** người dùng nói font nào thì dùng font đó (`"fonts"`), không nói thì để Montserrat; không trộn quá hai họ font. Màu `brand` lấy từ logo hoặc bộ nhận diện của thương hiệu trong đề.
3. **Lập dàn slide**, mỗi slide một dòng: `section | câu kết luận | các khối`. Cách gộp hay giãn xem mục "Giới hạn slide" bên dưới. Trong một deck, không dùng quá hai lần liên tiếp cùng một bố cục. Đọc riêng cột kết luận phải thấy được mạch lập luận. Chọn layout theo [references/design-rules.md](references/design-rules.md).
4. **Viết `deck.json`** theo [references/spec.md](references/spec.md). Mở mẫu cùng loại case trong `examples/` trước khi viết: `case-marketing-genz`, `demo` (marketing), `case-logistics-cang`, `case-esg-nong-nghiep`, `case-chien-luoc`, `case-tai-chinh`, `case-san-pham-so`, `case-nhan-su` (đã ghép khối); `case-logistics`, `case-esg` (mỗi slide một ý, gộp bằng `--limit`); `layouts-basic.json` và `layouts-extra.json` (từng layout).
5. **Dựng và soát:**
   ```
   python <skill>/scripts/build_deck.py deck.json deck.pptx
   python <skill>/scripts/qa_deck.py deck.pptx --out qa
   ```
   Xử lý mọi dòng `CẦN SỬA`: chữ dài thì cắt chữ, hoặc chỉnh tỉ lệ `h`, `w` của khối; hết cách mới tách slide. Dòng `GỢI Ý | ô còn trống nhiều`: thêm nội dung đã có trong bài, hoặc giảm `h`, `w` của khối đó. Sau đó mở từng ảnh `qa/sheet_N.jpg` để xem bằng mắt, nhìn kỹ hai lỗi người dùng hay chê: **rớt chữ** (cụm từ bị tách làm hai dòng khiến đọc mất nghĩa) và **khoảng trắng lớn**. Cụm nào bị tách thì nối bằng dấu `~` trong JSON, ví dụ `quyền~ngồi~lại`; từ ghép hay gặp thì thêm vào `scripts/compounds.txt`.
6. **Giao file** kèm danh sách ngắn: ảnh còn thiếu ở slide nào, số nào chưa có nguồn, font cần cài.

Thử nhanh kiểu hoặc màu khác mà không sửa JSON: thêm `--style neon --brand E6007E --slides 1,4,8`.

Cần cài một lần: `pip install -r <skill>/scripts/requirements.txt`. Xuất ảnh soát cần PowerPoint (Windows), hoặc LibreOffice và poppler.

## Giới hạn slide

| Đề cho | Cách làm |
|---|---|
| Không giới hạn, hoặc thuyết trình | Mỗi slide một ý, layout đơn. Thêm `section`, `statement` để đổi nhịp |
| 12–20 slide | Viết mỗi slide một ý, rồi chạy `--limit N` để tự gộp các slide cùng `section` |
| Dưới 12 slide | Tự ghép bằng `grid`, 3–5 khối mỗi slide, hoặc viết rời rồi `--limit` |

Cách nên dùng: viết `deck.json` mỗi slide một ý, và thêm `group_title` (câu kết luận chung) ở slide đầu mỗi `section`. Một file đó cho ra cả bản đầy đủ lẫn bản rút gọn:

```
python <skill>/scripts/build_deck.py deck.json ban-day-du.pptx
python <skill>/scripts/build_deck.py deck.json ban-10-slide.pptx --limit 10
```

Engine gộp các slide liền nhau, cùng `section`, khi đủ chỗ. Slide nào phải giữ riêng thì thêm `"keep": true`. Dòng `CẦN XEM` báo chỗ thiếu `group_title` hoặc vẫn vượt giới hạn.

## Chọn kiểu

Ảnh so sánh: `examples/styles.jpg` (theo hàng: neon, editorial; brand, consulting; earth, header; tabs).

| style | Trông thế nào | Hợp với |
|---|---|---|
| `consulting` | Trắng, xanh đậm, tiêu đề là câu dài căn trái, thanh phần ở đáy | Chiến lược, logistics, vận hành, tài chính |
| `earth` | Nền kem, xanh lá và cam, góc bo | ESG, môi trường, xã hội, nông nghiệp |
| `tabs` | Nền trắng, thanh tab các phần ở trên, tiêu đề giữa | Sản phẩm số, quản trị, bài nhiều bảng |
| `editorial` | Nền kem xen nền gradient tối, tiêu đề hai cỡ nối với câu kết luận | Case thương hiệu, câu chuyện cảm xúc, hàng cao cấp |
| `neon` | Nền đen, khối nhiều màu, chữ hoa đậm xen chữ viết tay | Gen Z, giải trí, làm đẹp, FMCG trẻ |
| `brand` | Phủ kín màu thương hiệu, nhãn và số lớn màu vàng | Thương hiệu có màu rất nhận diện |
| `header` | Dải tiêu đề gradient, bảng gọn, hai màu xanh và cam | Bài môn học, nghiên cứu, hội đồng giảng viên |

## Phân việc để tiết kiệm token

Chỉ chia khi có công cụ gọi subagent và deck từ 15 slide trở lên. Deck ngắn hơn thì tự làm luôn, vì chia ra còn tốn hơn.

- **Model chính:** đọc nội dung, chọn kiểu, lập dàn slide, quyết định cuối.
- **Haiku:** rút chữ và số từ file dài (docx, pdf, xlsx) ra ghi chú có kèm số trang.
- **Sonnet:** viết `deck.json` theo dàn đã chốt; soát ảnh `qa/sheet_N.jpg` và báo lại số slide cùng lỗi.

Giao cho subagent đường dẫn file, không dán lại nội dung. Không đọc lại `build_deck.py` khi chỉ cần dùng; `spec.md` đã đủ.

## Không làm

- Không bịa số, nguồn, trích dẫn khách hàng. Thiếu thì để `[cần số liệu]` và báo lại.
- Không chép slide, hình hay câu chữ của đội khác. Skill chỉ học cách bố cục.
- Không để ô `[ẢNH]` lọt vào bản nộp mà không nói cho người dùng.
