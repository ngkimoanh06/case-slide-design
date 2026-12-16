# Quy tắc thiết kế slide giải case

Nguồn chính là deck thi case đăng công khai trên LinkedIn, xem tháng 12/2026:

| Loại | Deck đã xem | Mức xem |
|---|---|---|
| Marketing | Closeup (quán quân CMO Think & Action), LG AI (á quân Marketing Challengers), đồng phục Giabaco (quán quân Marketing Journey) | gần trọn bộ, 20–26 slide |
| Marketing | GrabFood (quán quân Grab The Beyond), Colgate (quán quân H4TF Retail), Liberty, văn hóa Gen Z | 3–8 slide |
| Vận hành, logistics | kế hoạch mua hàng ô tô (LogiChain top 40), chuỗi cung ứng ghế máy bay Boeing, phân tích vận hành RMIT | 10, 28 và 1 slide |
| ESG | xử lý rác và tín chỉ carbon (TBS), FMCG bền vững (NBCC), Aramco | 14–18 slide |
| Chiến lược, tài chính | Thales và Rheinmetall | 18 slide |

Nhóm vận hành, ESG, chiến lược tìm bằng từ khóa, không phải bài nào cũng ghi rõ giải. Ba bộ slide của chủ repo chỉ dùng để tham khảo thói quen trình bày (thanh phần tràn ngang, bảng căn giữa). Mẫu nhỏ, nên coi đây là kinh nghiệm quan sát, không phải thống kê.

## Điều các deck đạt giải hay làm

1. **Một trang tóm tắt cả bài** ngay sau bìa. Giám khảo đọc một slide là nắm được lời giải.
2. **Đổi nhịp sáng tối.** Phân tích dùng nền sáng, insight và big idea chuyển sang nền tối hoặc ảnh tràn.
3. **Một màu chủ đạo của thương hiệu trong đề**, thêm một màu nhấn chỉ dành cho thứ cần nhìn đầu tiên.
4. **Luôn cho biết đang ở phần nào**, bằng thanh các phần tràn hết bề ngang ở mép trên, phần hiện tại tô đậm.
5. **Tương phản cỡ chữ trong tiêu đề**: từ khóa to hơn, khác màu hoặc là chữ viết tay.
6. **Số lớn đi trước, chữ giải thích theo sau.**
7. **Trong bảng so sánh, cột của mình được tô nổi**, các cột khác chìm xuống.
8. **Tactic nào cũng có hình mô phỏng**: màn hình điện thoại, bài đăng, quầy trải nghiệm. Giám khảo phải hình dung được nó ngoài đời.
9. **Người thật hoặc sản phẩm tách nền** ở bìa, persona và big idea.

10. **Mỗi slide một bố cục khác slide trước.** Cây, ma trận, mạng lưới, phễu, waterfall xen kẽ nhau; không dùng mãi một kiểu thẻ.
11. **Đặc nhưng có trật tự.** Khi bị giới hạn slide, mỗi slide chứa 3–6 khối xếp theo lưới, mỗi khối có nhãn riêng.
12. **Dải kết luận ở đáy** với deck chiến lược và ESG: một câu trả lời cho câu hỏi của slide.

## Mật độ

Số khối mỗi slide đi theo giới hạn của đề, xem mục "Giới hạn slide" trong `SKILL.md`. Slide ghép dùng chữ 9–13pt, slide một ý dùng chữ từ 14pt.

Cách giữ slide đặc mà vẫn đọc được:
- Một câu kết luận ở `title` nói thay cho cả slide. Không gom được một câu thì các khối đang lạc nhau, phải chia lại.
- Mỗi slide có **một** khối chính chiếm khoảng một nửa diện tích, các khối khác nhỏ hơn.
- Đi từ trái sang phải, trên xuống dưới: dữ kiện trước, rút ra sau.
- Trộn loại khối: một biểu đồ hoặc bảng, một cụm số lớn, một khối chữ. Không để bốn khối chữ cạnh nhau.
- Mỗi ô chữ tối đa 3 ý, mỗi ý một dòng rưỡi.

## Lỗi gặp nhiều, phải tránh

| Lỗi | Cách xử lý |
|---|---|
| Chữ quá nhỏ (bảng rủi ro 10 dòng × 9 cột) | Không xuống dưới 9pt. Giữ 3–5 rủi ro lớn nhất, phần còn lại đưa vào phụ lục |
| Tiêu đề chỉ là nhãn ("Phân tích SWOT", "Mechanism") | Nhãn để ở `kicker`, `title` là câu kết luận |
| Quá nhiều kiểu khung, viền và màu trong một deck | Một kiểu thẻ, một kiểu nhãn, theo engine |
| Căn đều hai bên trong cột hẹp, hở chữ | Căn trái |
| Ảnh nền rực nằm sau khối chữ | Phủ tối ảnh, hoặc đặt ảnh cạnh chữ |
| Ảnh chụp biểu đồ từ web | Nhập lại số, vẽ bằng biểu đồ gốc, ghi nguồn |
| Sai chính tả lặp trên thanh điều hướng ở mọi slide | Soát `sections` trước, vì lỗi ở đây nhân lên theo số slide |
| Slide cảm ơn trống | Nhắc lại câu chốt của bài |

## Nội dung nào dùng layout nào

Giới hạn dưới đây cho layout đứng một mình. Khi nằm trong `grid` thì lấy khoảng một nửa.

| Nội dung | Layout | Giới hạn chữ |
|---|---|---|
| Bìa, kết | `cover`, `closing` | tiêu đề ≤ 12 từ |
| Tóm tắt SCQAR, GET–TO–BY–VIA | `rows` | 3–5 dòng, mỗi dòng ≤ 30 từ |
| Câu mở, một con số gây chú ý | `statement` | ≤ 15 từ |
| Quy mô, số liệu thị trường | `stats` | 2–4 số |
| So sánh, xu hướng có số | `chart` | 3 ý bên cạnh, mỗi ý ≤ 20 từ |
| Đối thủ, tiêu chí | `table` + `highlight_col` | ≤ 6 dòng × 5 cột |
| Định vị | `map` | ≤ 7 điểm |
| SWOT | `swot` | ≤ 3 ý mỗi ô |
| Khách hàng mục tiêu | `persona` | 4 thẻ, mỗi thẻ 2–3 ý |
| Từ sự thật tới insight | `insight` | 3 sự thật, insight ≤ 35 từ |
| Big idea, key message | `bigidea` | tên ≤ 6 từ |
| Trước và sau, hiện tại và mong muốn | `compare` | 3–5 ý mỗi bên |
| Cơ chế, hành trình người dùng | `flow` | 3–7 bước, mỗi bước ≤ 20 từ |
| Kế hoạch theo giai đoạn | `phases` | 3 giai đoạn × 4–6 dòng |
| Lịch triển khai | `gantt` | ≤ 10 việc |
| Chi tiết một hoạt động | `tactic` | 3 khối, 1–3 mockup |
| KPI, ngân sách | `budget` | ≤ 6 hạng mục |
| Rủi ro | `risk` | 3–5 rủi ro |
| Các ý ngang hàng khác | `cards` | 2–8 thẻ |
| Chuyển phần trong deck dài | `section` | |

## Nhịp của deck

Mạch bài theo từng loại case: [case-types.md](case-types.md).

Cứ 4–5 slide đặc thì chèn một slide nhẹ (`statement`, `bigidea`, hoặc ảnh lớn).

## Bảng và cỡ chữ

- Nhãn khối là dải màu tràn hết bề ngang khối, chữ giữa. Bảng nối liền ngay dưới nhãn và rộng bằng nhãn.
- Trong bảng: căn giữa, cột đầu in đậm, viền rõ màu thương hiệu, các hàng lấp đầy chiều cao khối. Chỉ ô dài trên 42 ký tự mới căn trái.
- Chữ lớn chỉ hơn chữ thường vừa đủ để thấy thứ bậc. Trong `grid`: tiêu đề slide 20pt, số lớn 21pt, câu insight 16pt, nội dung 9–12pt. Đừng tự nâng lên khi ô còn trống; thêm nội dung hoặc thu nhỏ ô.

## Ngắt dòng và khoảng trắng

- Không để một chữ lẻ ở dòng cuối. Hoặc cả cụm nằm trên một dòng, hoặc kéo cả cụm xuống dòng dưới.
- Chỗ ngắt tốt: sau dấu phẩy, trước từ nối (và, để, cho, vào, trong...). Không ngắt giữa từ ghép, giữa số và đơn vị, giữa tên riêng.
- Engine tự làm ba việc trên, dựa vào bề rộng thật của Montserrat và Anton cùng danh sách `scripts/compounds.txt`. Vẫn phải nhìn lại ảnh vì danh sách không đủ mọi từ.
- Nhãn và nội dung của cùng một ô là một khối: căn giữa theo chiều dọc, khoảng cách trong mọi ô như nhau. Không để ô này chữ sát mép còn ô bên cạnh hở lớn.
- Hai cột đặt cạnh nhau phải cao bằng nhau và nặng ngang nhau. Bên ít chữ thì cho nền đậm và căn giữa, đừng để chữ trôi trên nền trống.
- Mỗi khối nên đầy khoảng 60–90%. Trống hơn thì thêm ý có trong bài hoặc thu nhỏ khối, đừng phóng to chữ.
- Big idea cũng nên có phần "vì sao" 2–3 ý mỗi thẻ, không để một cái tên giữa slide trống.

## Viết chữ

- `title` là câu kết luận, 8–16 từ, đánh dấu `==cụm quan trọng==` một lần.
- `takeaway` chỉ dùng khi nó nói thêm điều tiêu đề chưa nói.
- Đánh dấu `**đậm**` tối đa một cụm mỗi ô.
- Biểu đồ và số liệu phải có `source`.
