# Viết film.json

Đặt tệp UTF-8 trong thư mục của phim. Dùng `init` để lấy kịch bản chạy được rồi sửa. Đường dẫn âm thanh và tư liệu đều tính từ thư mục đó. Không dùng đường dẫn tuyệt đối, URL, `..`, hoặc đặt mã thực thi trong JSON. Các nguồn kiểm chứng có thể chứa liên kết trong phần mô tả.

## Một ví dụ đủ chạy

```json
{
  "title": "Điều còn thiếu trong cuốn sổ",
  "topic": "fiction",
  "voice": "Thiện Minh",
  "speed": 0.94,
  "music": true,
  "effects": true,
  "pronounce": {"80%": "tám mươi phần trăm"},
  "sources": {"so": "Tình huống giả định. 8 lượt trên tổng số 10 lượt."},
  "shots": [
    {
      "id": "mo",
      "kind": "book",
      "chapter": "Cuốn sổ",
      "title": "Còn thiếu / con số nào?",
      "cover": ["Sổ bến đò"],
      "refs": ["so"],
      "lines": [
        "Trong cuốn sổ chỉ ghi / 8 người đã qua sông.",
        {"text": "Thế còn bao nhiêu người / đã tới bến?", "pause": 0.8}
      ],
      "hold": 3
    },
    {
      "id": "dap",
      "kind": "study",
      "title": "8 trên 10",
      "refs": ["so"],
      "lines": ["Nếu 10 người đã tới, / thì 80% trong số họ đã qua sông."]
    }
  ]
}
```

## Dự án và lời kể

| Khóa | Cách dùng |
|---|---|
| `title`, `topic`, `shots` | Tên phim, một trong `book`, `history`, `quran`, `bible`, `society`, `fiction` và danh sách cảnh theo thứ tự. `demo` là tên mẫu cho `society`. |
| `sources` | Từ điển mã → mô tả hoặc liên kết và phần được dùng. Dữ liệu hậu trường. |
| `voice`, `speed` | Giọng có sẵn trong VieNeu v3 Turbo, mặc định Thiện Minh. Tốc độ 0.80–1.20, mặc định 0.94. Âm thanh tự thu giữ nguyên nhịp. |
| `music`, `effects` | Hai công tắc độc lập, mặc định cùng bật. Mẫu kinh sách tắt cả hai. |
| `pronounce` | Từ điển một từ hiển thị → một hay nhiều âm tiết viết bằng chữ. Phân biệt hoa thường. Ví dụ `{"Paris":"Pa ri","5/6/1911":"mùng năm tháng sáu năm một nghìn chín trăm mười một"}`. Với cụm nhiều từ, gán từng từ riêng. |

`lines` nhận chuỗi hoặc đối tượng `{"text":"…", "pause":0.7, "take":1}`. Không cần chỉ định `take` khi thu lần đầu. Chọn `take` từ 0 đến 99 khi muốn giữ một lượt cụ thể hay tạo lượt khác. Dùng `"audio":"audio/loi-01.flac"` trong đối tượng để tự cung cấp WAV hoặc FLAC dài 0,22–40 giây có đúng câu đã viết. Cắt phần nhạc, tạp âm và lời thừa trước. Bản thu vẫn được căn bằng mô hình tiếng Việt.

- Chèn ` / ` có khoảng trắng hai bên giữa các cụm phụ đề. Giữ dấu câu cạnh từ. Có thể dùng `"Năm 1999, / phố cổ được ghi danh."` Số viết liền từ 0 đến 999999 tự chuyển sang chữ. Số thập phân, mã, ngày, phân số, số có phần trăm và số có số 0 đầu nên khai báo cách đọc.
- Tối đa 64 ký tự mỗi lượt phụ đề, 86 âm tiết mỗi nhịp. Nên ngắn hơn nhiều, đặc biệt khi có từ dài. Giữ chữ nhấn mạnh trong hình bổ trợ cho câu kể. `pause` nhận 0,22–12 giây sau câu. `hold` là phần giữ thêm cuối cảnh.
- Không đưa tiêu đề, nguồn hoặc chỉ dẫn sân khấu vào lời trừ khi người kể cần nói ra. `say` là giá trị nội bộ sinh từ `pronounce`.

## Trường chung của một cảnh

| Khóa | Ý nghĩa |
|---|---|
| `id`, `kind` | Mã riêng bắt đầu bằng chữ thường ASCII, còn lại là chữ thường ASCII, số, gạch dưới hoặc gạch nối. `kind` chọn đúng một loại trong bảng dưới. |
| `chapter` | Tên chương mới. Cảnh kế tiếp kế thừa tên này. Đổi tên sẽ tạo mốc chương trong MP4. |
| `title`, `tag` | Tựa ngắn và nhãn nhỏ. Tựa tối đa ba dòng tách bằng ` / `, mỗi dòng đến 39 ký tự. Với biểu đồ, dòng thời gian và ghi công dùng một dòng. Các cảnh có bảng viết tay dùng `sign` riêng. |
| `refs` | Danh sách mã trong `sources`. Ghi công nhìn thấy trong phim qua cảnh `credits`. |
| `lines` hoặc `duration` | Chọn một. `lines` có ít nhất một câu, độ dài cảnh chạy theo giọng. `duration` dành cho cảnh không lời 1–120 giây. Phim có lời cần ít nhất một câu trong toàn bộ dự án. |
| `transition` | Đầu cảnh dùng `dissolve` (mặc định), `dip` qua nền tối để đổi ý hoặc `cut` để cắt thẳng. Chỉ một nhãn và một lượt phụ đề được phép hiện tại mỗi thời điểm. |
| `hold`, `fx` | Giữ thêm 0–20 giây. `fx` thay danh sách âm thanh mặc định. Ví dụ `[[0.25,"paper"],[2.1,"pencil"]]`, giây tính từ đầu cảnh. Dùng `[]` để tắt riêng. |

Tên âm thanh có sẵn gồm `step`, `move`, `paper`, `sonar`, `waves`, `breeze`, `horn`, `pencil`, `rain`, `tap`, `bird`, `gear`, `bell`. Lựa chọn phải ăn khớp với vật đang chuyển động.

## Mười bốn loại cảnh

| `kind` | Dữ liệu và cách dùng |
|---|---|
| `river` | Thuyền, nước, tre, ánh đèn. `time` nhận `dawn`, `dusk` hoặc `night`. Cảnh vẽ minh họa vùng sông nước. |
| `village` | Nhân vật dừng trước bảng. `sign` gồm 1–2 dòng, tối đa 17 ký tự mỗi dòng. `time` như trên. `character` từ 0 đến 3. |
| `study` | Viết dưới ánh đèn. Giữ cùng `character` nếu trở lại cùng người. |
| `book` | Bìa minh họa tự vẽ. Cần `title` và `cover` gồm 1–3 dòng ngắn. |
| `wind` | Động tác áo trong gió hoặc nắng. `time` nhận `wind` hay `sun`. |
| `night` | `prop` nhận `sky` với các ngôi sao, `well` với chiếc gàu, hoặc `cistern` với bể cạn. |
| `globe` | `point` theo thứ tự [kinh độ, vĩ độ] dạng thập phân, `place` tên ngắn. Dùng kinh độ đông dương, tây âm. |
| `map` | Như `globe`. `zoom` gồm hai bề rộng góc nhìn ngang theo độ. `[68,27]` tiến vào, `[27,68]` lùi ra. Tùy chọn `detail` xem phần dưới. |
| `photo` | `file` là ảnh JPEG, PNG hoặc WebP cục bộ. `caption` ghi điều đang thấy, `rights` ghi tác giả, quyền dùng và điều kiện. Có `title` thì ảnh chuyển sang phải. |
| `clip` | Như ảnh, dùng MP4, MOV hoặc WebM có sẵn, tối đa 4K. `start` theo giây, bỏ âm thanh gốc. Đoạn nguồn phải đủ dài cho cả `hold`. Chuẩn bị video đúng chiều trước khi nối. |
| `timeline` | `title` và `rows` gồm 2–5 cặp, ví dụ `[["1919","Đề nghị"],["1920","Quyết định"]]`. Cả hai phần tử là chuỗi. |
| `chart` | `title`, `rows` gồm 2–5 cặp [nhãn, số], `max` dương, `unit` là đơn vị. Cột bắt đầu ở 0. Số cần nằm trong thang. Dùng `unit` là `%` và `max` là 100 cho tỉ lệ 0–100. |
| `question` | `title` là câu hỏi. Dùng `hold` khoảng 3–5 giây cho đồng hồ đếm ngược. Giải sau cảnh này. |
| `credits` | `title` và `items` gồm 1–7 dòng, mỗi dòng đến 90 ký tự. Chia thẻ khi dài. Dành đủ thời gian để đọc. |

Ở `chart` và `timeline`, khi số nhịp lời bằng số hàng thì mỗi hàng bắt đầu theo câu tương ứng. Các trường hợp khác sẽ hiện lần lượt theo thời gian. Với `file`, môi trường dựng phải có tệp tương ứng, không tự tải tư liệu từ `sources`.

## Bản đồ gần

Nền đi kèm phù hợp cho vị trí ở cấp vùng. Chọn `"detail":7` với `"zoom":[48,8]` để tiến gần hơn, rồi chạy `maps`. Độ chi tiết 2–8 là mức ô Web Mercator. Mức 6, 7, 8 có thể thử với góc cuối khoảng 16°, 8°, 4°. Ô chi tiết chỉ hiện khi phủ kín khung hình. Đừng dùng mức 8 cho một góc nhìn rộng 60° rồi kỳ vọng tăng nét. Bề mặt Trái Đất năm 2004 không đủ để xác định ngôi nhà hay tái dựng ranh giới cổ. Đổi sang tư liệu địa phương có quyền sử dụng nếu cần mức đường phố.

## Tạo một chuyển động riêng

Sao chép thư mục skill vào phần công cụ của dự án nếu muốn thay mã. Mở `scripts/illustrate.py` xem `river` hoặc `wind`, dùng `scripts/ve.py` cho đường nét. Tạo hàm `ten_canh(s,t,d)` nhận dữ liệu, giây cục bộ và độ dài cảnh. Giữ chuyển động khi `t` vượt `d` tối đa 0,52 giây ở cú chuyển. Ví dụ một dấu mực in xuống giấy rồi nước mực loang.

```python
def seal(s, t, d):
    box(0, 0, 1280, 720, vg(0, 720, "193748", "0a1926"))
    with group(845, 345, 1 + .06 * slow(t / d), -6):
        box(-196, -215, 392, 430, "ecd6aa", 1, 4)
        k = smooth((t - .8) / .4)
        for r in (63, 72):
            o(0, 27, r * k, r * k, "9a3426", k, 4)
        txt("ĐÃ NHẬN", 0, 35, 22, "9a3426", k)
        y = -250 + 240 * smooth(t / .8) - 220 * smooth((t - 1) / .7)
        box(-80, y, 160, 43, "5b3228", 1, 7)
        box(-23, y - 80, 46, 86, "993b28", 1, 12)
```

Thêm `"seal"` vào `KINDS` trong `story.py` và ánh xạ `"seal"` tới `art.seal` ở `scene` trong `screen.py`. Khai báo và kiểm tra trường mới nếu cần. Đặt `fx` có tiếng `tap` ở 0,8 giây. Thêm nhãn minh họa vào `LABELS`. Kiểm tra ít nhất đầu, giữa, cuối và lúc nối cảnh. Chỉ dùng mã đã xem xét, không nạp mã từ bên trong kịch bản.
