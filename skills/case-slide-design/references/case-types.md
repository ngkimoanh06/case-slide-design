# Bố cục theo loại case

Nhận loại case trước, rồi lấy mạch bài và layout hợp loại đó. Case lai (ví dụ ESG cho chuỗi lạnh) thì lấy mạch của câu hỏi chính trong đề, mượn layout của loại kia. Brief của đề luôn được ưu tiên hơn bảng này.

## Nhận nhanh

| Đề hỏi về | Loại | Kiểu nên dùng | Dấu hiệu riêng của slide |
|---|---|---|---|
| Chiến dịch, insight, truyền thông, ra mắt | Marketing | `neon`, `editorial`, `brand` | Ảnh người, big idea, mockup, phễu |
| Chi phí, kho, tuyến, tồn kho, nhà cung cấp | Logistics, vận hành | `consulting` | Sơ đồ mạng lưới, waterfall chi phí, ma trận hai trục |
| Phát thải, bền vững, cộng đồng, quản trị | ESG | `earth` | Ba trụ cột, ma trận trọng yếu, mức nền và mục tiêu, vòng tuần hoàn |
| Gia nhập thị trường, M&A, tăng trưởng | Chiến lược | `consulting` | Bảng chấm điểm phương án, cây vấn đề, kịch bản |
| Định giá, đầu tư, dòng tiền | Tài chính | `consulting`, `header` | Nhiều biểu đồ nhỏ, bảng số, độ nhạy |
| Tính năng, ứng dụng, quy trình số | Sản phẩm số | `tabs`, `brand` | Hành trình có đường cảm xúc, màn hình, cơ chế |
| Nhân sự, văn hóa, tổ chức | Nhân sự | `editorial`, `tabs` | Hành trình nhân viên, trụ cột, trước và sau |

## Marketing

| Phần | Câu hỏi | Layout |
|---|---|---|
| Bối cảnh | Thị trường đang ở đâu? | `chart`, `stats`, `funnel` (TAM–SAM–SOM) |
| Đối thủ | Khoảng trống ở đâu? | `map`, `table` có cột tô nổi |
| Khách hàng | Họ là ai, vướng gì? | `hero` có `quotes`, `bubbles`, `journey` |
| Insight, ý tưởng | Vì sao họ đổi hành vi? | `ladder` + `splash` trên một slide, `compare` |
| Kế hoạch | Làm gì, khi nào? | `phases`, `tactic`, `gantt` |
| Hiệu quả | Tốn bao nhiêu, đo gì? | `budget`, `funnel`, `risk` |

Riêng loại này: slide phải có hình và có giọng khách hàng.
- Ít nhất một nửa số slide nội dung có nhân vật, sản phẩm hoặc mockup. Dùng PNG tách nền (`cutout: true`) để nhân vật đè lên khối, không đóng khung.
- Không để cả slide toàn bảng và ô chữ. Đổi một khối chữ thành `bubbles`, `splash` hoặc `hero`.
- Màu thương hiệu cho khối chính, màu nhấn chỉ cho nhãn và số cần nhìn; không phủ một màu lên mọi thanh.

## Logistics, vận hành

| Phần | Câu hỏi | Layout |
|---|---|---|
| Tóm tắt | Đề xuất gì, tiết kiệm bao nhiêu? | `rows` + `stats` |
| Hiện trạng | Hàng đi thế nào, nghẽn ở đâu? | `network`, `journey` (quy trình as-is, đường cảm xúc đổi thành mức nghẽn) |
| Chẩn đoán | Tiền mất ở khâu nào, vì sao? | `waterfall`, `tree`, `chart` |
| Phân nhóm | Nhóm hàng nào xử lý kiểu nào? | `matrix` (Kraljic, ABC-XYZ) |
| Chọn phương án | Vì sao là phương án này? | `score`, `table` |
| Triển khai | Chạy thử và mở rộng ra sao? | `timeline`, `gantt`, `flow` |
| Tài chính, rủi ro | Bao lâu hoàn vốn, hỏng ở đâu? | `chart` posneg, `table` kịch bản, `risk` |

Riêng loại này: số có đơn vị trên từng đơn, từng chuyến; sơ đồ ghi km, giờ, công suất; nút nghẽn để `hot`.

## ESG

| Phần | Câu hỏi | Layout |
|---|---|---|
| Vì sao bây giờ | Không làm thì mất gì? | `tree`, `stats` |
| Trọng yếu | Chủ đề nào đáng làm trước? | `map` (ma trận trọng yếu), `table` bên liên quan |
| Chiến lược | Làm gì ở E, S, G? | `pillars`, `cycle` (vòng vật liệu) |
| Tác động | Từ đâu tới đâu, nhờ việc gì? | `targets`, `waterfall` mức giảm |
| Tài chính | Có lãi không? | `chart` posneg, `table` |
| Lộ trình, kiểm chứng | Đo thế nào, ai kiểm? | `phases` có hàng "cổng kiểm tra", `risk` (nhớ rủi ro tẩy xanh) |

Riêng loại này: mọi mục tiêu phải có năm nền, năm đích và đơn vị; ghi khung báo cáo (GRI, SBTi, SDG) khi nội dung có nêu; nói cả phần chưa làm được.

## Chiến lược, tài chính

| Phần | Câu hỏi | Layout |
|---|---|---|
| Câu trả lời trước | Nên hay không nên? | `rows`, `compare` |
| Ngành và công ty | Đang ở vị thế nào? | `grid` nhiều `chart` nhỏ + `text` |
| Cây vấn đề | Cần trả lời những câu hỏi con nào? | `tree` |
| Phương án | Chọn gì, theo tiêu chí nào? | `score`, `matrix` |
| Số liệu | Đáng giá bao nhiêu? | `waterfall`, `table` kịch bản, `chart` |
| Thực hiện | Ai làm gì, rủi ro gì? | `timeline`, `risk` |

Riêng loại này: mỗi slide có `takeaway` ở đáy; tiêu đề là câu trả lời, đọc riêng các tiêu đề thành một bài tóm tắt.

## Giữ cho bố cục đa dạng

- Hai slide liền nhau không cùng layout. Ba slide thẻ chữ liên tiếp là dấu hiệu phải đổi một slide thành hình.
- Với mỗi ý, hỏi quan hệ giữa các phần là gì: nhân quả thì `tree`, dòng chảy thì `network` hoặc `flow`, đánh đổi thì `matrix` hoặc `score`, cộng dồn thì `waterfall`, lặp lại thì `cycle`, thu hẹp thì `funnel`, theo thời gian thì `timeline`.
- Deck trên 12 slide nên có ít nhất 6 layout khác nhau và 1–2 slide nền tối hoặc ảnh lớn.
- Trong `grid`, đổi tỉ lệ cột (7:5, 4:4:4, 3:9) giữa các slide, và đổi bên đặt khối chính.
