# Kể chuyện bằng phim · viet-story-video

Một skill cho Codex để làm phim giải thích bằng tiếng Việt. Bắt đầu từ tài liệu, một chủ đề hay một câu hỏi. Codex tìm căn cứ, viết lời và chọn cách kể. Bộ dựng đi kèm tạo hoạt họa, giọng VieNeu, nhạc, phụ đề khớp lời và xuất một tệp MP4.

[![Xem phim Chuyến đò cuối. Từ chiếc đò trên sông đến bản đồ Hội An và tấm bảng hết chỗ.](media/preview.gif)](https://raw.githubusercontent.com/thanhpham1108/viet-story-video/main/media/demo.mp4)

**[Xem hoặc tải phim mẫu có tiếng · 1 phút 05 giây](https://raw.githubusercontent.com/thanhpham1108/viet-story-video/main/media/demo.mp4)** · [Đọc kịch bản](skills/viet-story-video/assets/demo.json)

Hôm nay đò chở được nhiều người hơn hôm qua. Vì sao trên bờ lại có nhiều người đứng đợi hơn? Phim mẫu dùng một câu chuyện hư cấu để người xem tự phát hiện vai trò của mẫu số.

## Cài trong Codex

Dán dòng này vào một cuộc trò chuyện có `skill-installer`.

```text
$skill-installer install https://github.com/thanhpham1108/viet-story-video/tree/main/skills/viet-story-video
```

Ở lượt tiếp theo, thử một yêu cầu cụ thể.

```text
Dùng $viet-story-video dựng một phim 5 phút về Hội An trước khi được ghi danh di sản.
Mở bằng câu chuyện ở bến sông. Dùng bản đồ để định vị, phân biệt hai mốc dễ nhầm,
kể bằng giọng Thiện Minh và cho người xem thời gian tự trả lời. Kiểm tra nguồn,
dựng thử, nghe lại rồi giao một MP4 1080p.
```

Lần đầu, cho phép Codex tạo môi trường Python 3.12 riêng và cài phụ thuộc. Cần mạng để tải VieNeu và mô hình căn lời. Máy đã có mô hình có thể dựng ngoại tuyến với nền bản đồ có sẵn. Đã kiểm thử trên Windows, chạy CPU.

## Chọn cách kể

| Muốn làm phim về | Mẫu chạy được | Điều dẫn dắt câu chuyện |
|---|---|---|
| Sách | [Chiếc áo giữa đường](skills/viet-story-video/assets/book.json) | Gió và nắng làm tấm áo thay đổi thế nào? |
| Qur’an | [Chiếc gàu xuống giếng](skills/viet-story-video/assets/quran.json) | Những ngôi sao, giếng nước và đoạn trích trong surah Yusuf |
| Kinh Thánh | [Chiếc áo trở về](skills/viet-story-video/assets/bible.json) | Theo chiếc áo trong Sáng Thế 37, phân biệt bản văn với suy ngẫm |
| Lịch sử | [Hai mốc của Hội An](skills/viet-story-video/assets/history.json) | Từ địa cầu tới bờ sông, tách thời kỳ thương cảng khỏi năm ghi danh |
| Xã hội | [Chuyến đò cuối](skills/viet-story-video/assets/demo.json) | Tình huống, dự đoán, hai biểu đồ và câu hỏi mang về |

Các mẫu kinh sách là lời kể lại bằng tiếng Việt, có chỗ dẫn theo câu. Hình ảnh dùng cảnh vật và đạo cụ, mặc định tắt nhạc và hiệu ứng. Hãy chọn bản dịch phù hợp với cộng đồng của bạn.

## Điều gì giữ cho các phim cùng phong cách?

- **Cách kể** đi từ một điều khó hiểu tới quyết định, hệ quả và câu hỏi có thể áp dụng vào đời sống. Có hướng dẫn riêng cho phim dài 30–50 phút.
- **Hình ảnh** dùng cùng nét vẽ, màu xanh đêm, ánh đèn ấm và phông tiếng Việt. Có 14 loại cảnh gồm bản đồ, địa cầu, hoạt họa nhân vật hư cấu, bìa sách, ảnh, clip tư liệu, biểu đồ, dòng thời gian, câu hỏi và ghi công.
- **Âm thanh** thu theo từng nhịp với VieNeu v3 Turbo. Có thể chọn lần đọc khác hoặc dùng giọng tự thu. Phụ đề tô vàng theo mốc phát âm. Nhạc tự hạ khi có lời.
- **Dựng tiếp** từ đoạn đã lưu. Sửa một câu rồi chạy lại cùng lệnh. Trước khi giao, bộ dựng giải mã toàn bộ MP4, đối chiếu thời lượng, khung hình, tiếng và mốc phụ đề.

Khung hình mới cần đạo cụ hay kiến trúc đặc thù có thể được lập trình thêm. Chất lượng nội dung vẫn phụ thuộc vào việc đọc nguồn, viết kịch bản và xem lại bản dựng. Bộ dựng Python nhận `film.json`. Khi chạy riêng bằng terminal, bạn tự biên tập tệp này.

## Chạy từ repo

Sau khi tải repo, mở terminal tại thư mục gốc. Thay `python` bằng lệnh Python 3.12 trong môi trường riêng. Với PowerShell, xem [lệnh tạo môi trường và xử lý dấu tiếng Việt](skills/viet-story-video/references/production.md).

```sh
python -m pip install -r skills/viet-story-video/scripts/requirements-voice.txt
python skills/viet-story-video/scripts/film.py doctor --voice
python skills/viet-story-video/scripts/film.py init phim-dau --example demo
python skills/viet-story-video/scripts/film.py lint phim-dau
python skills/viet-story-video/scripts/film.py board phim-dau
python skills/viet-story-video/scripts/film.py render phim-dau --width 1280
python skills/viet-story-video/scripts/film.py verify phim-dau
```

Kết quả ở `phim-dau/film.mp4`. Dùng `--width 1920` cho Full HD. Để thử nhanh trước khi tải mô hình, cài `requirements.txt`, chạy `doctor`, `init` và `animatic phim-dau`. Bản nháp có nhãn, chưa có giọng đọc. Dùng `python -m unittest discover -s tests -v` để kiểm tra bộ dựng.

## Tài liệu

[Quy trình của skill](skills/viet-story-video/SKILL.md) · [Đạo diễn và nhịp kể](skills/viet-story-video/references/direction.md) · [Thẩm định nguồn](skills/viet-story-video/references/topics.md) · [Định dạng phim và cách thêm cảnh](skills/viet-story-video/references/script.md) · [Cài đặt và xử lý lỗi](skills/viet-story-video/references/production.md)

## Quyền sử dụng

Mã và phần minh họa gốc của dự án được chia sẻ theo [MIT](LICENSE). Phông Be Vietnam Pro và Lora kèm giấy phép OFL. Địa hình lấy từ Natural Earth. Xem [nguồn tài sản, mô hình và ghi công](skills/viet-story-video/references/credits.md). Repo không chứa trọng số mô hình, phim riêng của người dùng, tài liệu học tập hay tài khoản dịch vụ.
