# Cấu trúc deck.json

```json
{
  "title": "Tên deck",
  "author": "Tên đội",
  "style": "tabs",
  "brand": "C2186B",
  "accent": "F59E0B",
  "sections": ["Tổng quan", "Thị trường", "Giải pháp"],
  "slides": [ { "layout": "cover", "title": "..." } ]
}
```

| Trường chung | Ý nghĩa |
|---|---|
| `style` | `tabs`, `editorial`, `neon`, `brand`, `header` |
| `brand`, `accent` | mã màu hex: màu chủ đạo, màu nhấn |
| `palette` | 3–4 màu cho các khối của kiểu `neon` (tùy chọn) |
| `sections` | tên các phần trên thanh tràn hết bề ngang ở mép trên mỗi slide, nên có 3–6 phần, tên ngắn. Bỏ trống thì lấy từ `section` của các slide |
| `head`, `body`, `script` | đổi font. Font phải có dấu tiếng Việt |
| `nav`, `page_numbers` | `false` để tắt |

Chữ: `**đậm**`, `==nhấn màu==`, `\n` xuống dòng, `~` giữa hai chữ để giữ chúng trên cùng một dòng (`Tuần~Yên`). Trường `text` nhận chuỗi, hoặc danh sách `["ý 1", "ý 2"]` để thành gạch đầu dòng.

Đường dẫn ảnh tính từ thư mục chứa `deck.json`. Ảnh tự cắt vừa khung. Chưa có ảnh thì bỏ `image` và ghi `image_label` mô tả ảnh cần có: engine để ô giữ chỗ và nhắc lại.

## Trường dùng cho mọi slide nội dung

`section`, `kicker` (nhãn ngắn), `title` (câu kết luận), `takeaway` (dải kết luận dưới đáy), `source` (nguồn), `notes` (lời nói), `dark: true` (nền tối).

Riêng kiểu `editorial`, `kicker` hiện thành tiêu đề hai cỡ: từ đầu nhỏ, phần sau lớn. Nên viết 2–3 từ, ví dụ "Executive summary". Kiểu `neon` không hiện `kicker`.

## Slide ghép nhiều khối: `grid` (dùng nhiều nhất)

```json
{"layout": "grid", "section": "Thị trường", "title": "Câu kết luận", "takeaway": "...", "source": "...",
 "grid": [
   {"h": 3, "cols": [
     {"w": 7, "heading": "Nhãn khối", "layout": "chart", "chart": {}},
     {"w": 5, "stack": [
       {"h": 1, "heading": "Quy mô", "layout": "stats", "stats": []},
       {"h": 1, "heading": "Rút ra", "text": ["ý 1", "ý 2"]}]}]},
   {"h": 2, "cols": [{"layout": "table", "headers": [], "rows": []}]}]}
```

- `grid` là các hàng, `h` là tỉ lệ chiều cao. `cols` là các cột, `w` là tỉ lệ bề ngang. `stack` xếp chồng nhiều khối trong một cột.
- Mỗi khối nhận đúng các trường của layout tương ứng ở bảng dưới, thêm `heading` (nhãn khối) và `size` (cỡ chữ lớn nhất, mặc định 12.5).
- Layout ghép được: `rows`, `stats`, `cards`, `chart`, `table`, `map`, `swot`, `persona`, `insight`, `compare`, `flow`, `phases`, `gantt`, `tactic`, `budget`, `risk`.
- Khối chỉ có trong grid: chữ `{"heading", "text", "hot": true}`, câu lớn `{"layout": "quote", "text"}`, ảnh `{"image" hoặc "image_label", "frame"}`.
- `source` và `takeaway` ghi ở slide, không ghi trong khối.
- Chỗ cần tối thiểu, theo chiều cao vùng nội dung: `chart`, `table`, `flow`, `insight` khoảng 40%; `persona`, `phases` khoảng 55%; `tactic` cả chiều cao.

## Các layout

| layout | Trường riêng |
|---|---|
| `cover`, `closing` | `kicker`, `title`, `subtitle`, `team`, `logos: [ảnh]`, `image` hoặc `image_label`, `frame` |
| `section` | `section` (để lấy số thứ tự) hoặc `number`, `title`, `subtitle` |
| `statement` | `label`, `title`, `subtitle`, `black: true` |
| `rows` | `rows: [{label, text, hot}]` |
| `stats` | `stats: [{value, label, note, hot}]`, `cards: [{title, text}]` |
| `cards` | `cards: [{title, text}]`, trên 4 thẻ thì tự chia hai hàng |
| `chart` | `chart`, `points: ["..."]` hoặc `[{title, text}]` |
| `table` | `headers`, `rows`, `widths`, `align: ["l","c","r"]` (bỏ trống thì căn giữa, ô dài căn trái), `highlight_col` (đếm từ 0) |
| `map` | `axes: {left, right, top, bottom}`, `items: [{name, x, y, hot}]` với x, y từ 0 đến 100, `points` |
| `swot` | `s`, `w`, `o`, `t`: mỗi trường một danh sách |
| `persona` | `name`, `image` hoặc `image_label`, `facts: [..]`, `quote`, `cards` (tối đa 4) |
| `insight` | `truths: [{label, text}]`, `insight` |
| `bigidea` | `idea`, `label`, `message`, `why: [{title, text}]`, `image` (ảnh tràn, tự phủ tối) |
| `compare` | `left: {title, text}`, `right: {title, text}`, `bridge` |
| `flow` | `steps: [{title, text, result}]` |
| `phases` | `phases: [{name, time}]`, `rows: [{label, cells, hot}]`. `cells` có một phần tử thì ô trải hết các giai đoạn |
| `gantt` | `periods`, `tasks: [{name, start, end, group, label}]` (cột đếm từ 0), `milestones: [{at, label}]` |
| `tactic` | `tag`, `blocks: [{label, text}]`, `mockups: [{image, label, frame, caption}]` (1–3), `split` (phần bề ngang dành cho chữ, ví dụ 0.58) |
| `budget` | `kpis: [{value, label}]`, `headers`, `rows`, `total`, `widths`, `align`, `chart` |
| `risk` | `risks: [{risk, cause, l, i, action}]`, `l` và `i` từ 1 đến 5. Tự tính điểm, xếp thứ tự và tô màu |

`frame`: `phone`, `browser`, hoặc bỏ trống.

`chart`: `{type, title, categories, series: [{name, values}], highlight, format}`
- `type`: `column`, `bar`, `stacked`, `line`, `doughnut`
- `highlight`: số thứ tự cột cần tô màu, đếm từ 0. Các cột khác thành xám
- `format`: kiểu số của Excel, ví dụ `0%`, `#,##0`, `0.0"%"`
- `doughnut` hiện phần trăm; muốn hiện số gốc thì thêm `"show_value": true`
