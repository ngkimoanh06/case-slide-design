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
| `style` | `consulting`, `earth`, `tabs`, `editorial`, `neon`, `brand`, `header` |
| `brand`, `accent` | mã màu hex: màu chủ đạo, màu nhấn |
| `palette` | 3–4 màu cho các khối của kiểu `neon` (tùy chọn) |
| `sections` | tên các phần trên thanh tràn hết bề ngang ở mép trên mỗi slide, nên có 3–6 phần, tên ngắn. Bỏ trống thì lấy từ `section` của các slide |
| `fonts` | bộ font: `montserrat` (mặc định), `be-vietnam`, `lexend`, `playfair`, `anton`, `segoe`, `arial`; hoặc tên một font; hoặc `{"head": "...", "body": "...", "accent": "..."}`. Font phải có dấu tiếng Việt |
| `nav` | `top`, `bottom` hoặc `false`. Bỏ trống thì theo kiểu: `neon`, `consulting`, `earth` ở dưới, còn lại ở trên |
| `heading_style` | nhãn khối trong `grid`: `bar` (dải màu hết bề ngang), `chip` (nhãn tròn và đường kẻ), `plain` (chữ và gạch chân). Ghi được cho từng khối |
| `limit` | số slide tối đa, giống `--limit` |
| `page_numbers` | `false` để tắt |

Chữ: `**đậm**`, `==nhấn màu==`, `\n` xuống dòng, `~` giữa hai chữ để giữ chúng trên cùng một dòng (`Tuần~Yên`). Trường `text` nhận chuỗi, hoặc danh sách `["ý 1", "ý 2"]` để thành gạch đầu dòng.

Đường dẫn ảnh tính từ thư mục chứa `deck.json`. Ảnh tự cắt vừa khung. Chưa có ảnh thì bỏ `image` và ghi `image_label` mô tả ảnh cần có: engine để ô giữ chỗ và nhắc lại.

## Trường dùng cho mọi slide nội dung

`section`, `kicker` (nhãn ngắn), `title` (câu kết luận), `takeaway` (dải kết luận dưới đáy), `source` (nguồn), `notes` (lời nói), `dark: true` (nền tối), `group_title` (câu kết luận chung khi bị gộp), `group_kicker`, `keep: true` (không gộp, không bỏ).

`kicker` là nhãn đề mục nền đặc ở đầu trang, một dòng, cùng định dạng trên mọi slide và mọi kiểu; `title` nằm cùng hàng bên phải. Viết 1–3 từ: "Executive summary", "Market gap", "Core insight". Slide nội dung nào cũng nên có, và cả deck dùng một ngôn ngữ cho các nhãn này.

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
- Layout ghép được: `rows`, `stats`, `cards`, `chart`, `table`, `map`, `swot`, `persona`, `insight`, `compare`, `flow`, `phases`, `gantt`, `tactic`, `budget`, `risk`, `matrix`, `score`, `tree`, `network`, `waterfall`, `journey`, `timeline`, `pillars`, `targets`, `cycle`, `funnel`, `numbered`, `hero`, `ladder`, `splash`, `bubbles`.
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

### Layout cho chiến lược, vận hành, ESG

| layout | Trường riêng |
|---|---|
| `matrix` | `axes: {x, y}`, `quads`: 4 ô `{title, text, hot}` theo thứ tự trên-trái, trên-phải, dưới-trái, dưới-phải |
| `score` | `criteria: [{name, weight}]`, `options: [{name, scores: [0–4], hot}]`. Tự tính điểm tổng trên 100, vẽ vòng Harvey |
| `tree` | `root`, `branches: [{name, hot, children: ["..." hoặc {name, hot}]}]` |
| `network` | `tiers: [{name, nodes: [{name, note, hot}]}]`, `links: [["từ", "đến", "nhãn"]]` (bỏ trống thì nối hết) |
| `waterfall` | `steps: [{name, value}, {name, value: null, total: true}]`, `lower_is_better`, `format` (kiểu Python, ví dụ `{:.1f}`) |
| `journey` | `stages`, `rows: [{label, cells, hot}]`, `mood: [1–5]`, `mood_notes`, `mood_label` |
| `timeline` | `events: [{time, title, text, hot}]`, trên 4 mốc thì tự xếp so le |
| `pillars` | `pillars: [{letter, title, text, kpi, kpi_label, color}]`, `base` (dải nền móng) |
| `targets` | `rows: [{name, base, target, unit, note}]`, `base_label`, `target_label` |
| `cycle` | `center`, `steps: [{title, text}]` (3–6 bước) |
| `funnel` | `stages: [{name, value, text}]` |
| `numbered` | `items: [{title, text}]` |
| `hero` | `image` (PNG tách nền thì thêm `cutout: true`), `name`, `left`, `right`: `[{title, text}]`, `quotes: ["..."]` |
| `ladder` | bậc thang insight: `rows: [{label, text}]`, `insight`, `image` + `cutout` (nhân vật đứng bên phải) |
| `splash` | khối big idea đặt trong grid: `idea`, `message`, `label`, `tags`, `image` + `cutout` |
| `bubbles` | câu nói của khách: `quotes: ["..."]` |

`matrix`, `score`, `tree`, `network`, `waterfall`, `targets`, `cycle` nhận thêm `points`: cột "rút ra" bên phải.

`frame`: `phone`, `browser`, hoặc bỏ trống.

`chart`: `{type, title, categories, series: [{name, values}], highlight, format}`
- `type`: `column`, `bar`, `stacked`, `line`, `doughnut`
- `posneg: true`: cột dương xanh, cột âm đỏ (dòng tiền, chênh lệch)
- `highlight`: số thứ tự cột cần tô màu, đếm từ 0. Các cột khác thành xám
- `format`: kiểu số của Excel, ví dụ `0%`, `#,##0`, `0.0"%"`
- `doughnut` hiện phần trăm; muốn hiện số gốc thì thêm `"show_value": true`
