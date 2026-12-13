---
name: viet-story-video
description: "Dựng hoặc sửa phim kể chuyện tiếng Việt có lời VieNeu, phụ đề đồng bộ, bản đồ định vị và hoạt họa theo lớp. Dùng khi cần video giải thích, tóm tắt sách, kể một đoạn Qur’an hay Kinh Thánh, phim lịch sử, xã hội, hoặc khi muốn làm lại phong cách Chuyến đò cuối từ nguồn mới. Có thể dùng riêng để lên kịch bản hay kiểm tra phim nếu người dùng yêu cầu."
---

# Kể chuyện bằng phim

Đưa người xem vào một tình huống cụ thể. Đến cuối phim, họ có thể tự giải thích vì sao kết quả xảy ra và dùng ý vừa học vào một trường hợp khác.

## Xác định đầu ra

- Khi người dùng muốn phim, làm đến một MP4 hoàn chỉnh, tự nghe và xem lại trước khi giao. Nếu họ chỉ yêu cầu ý tưởng, kịch bản, kế hoạch hoặc sửa một phần, dừng đúng phạm vi đó.
- Dùng tiếng Việt tự nhiên, ngôi kể và mức chi tiết theo người xem. Nếu chưa có thông số, chọn 16∶9, 1080p, 30 fps, giọng Thiện Minh, phụ đề trong hình. Suy ra thời lượng từ lượng tư liệu. Phim dài có chương và các lần quay về câu hỏi ban đầu.
- Tách mỗi phim ra một thư mục riêng. Giữ PDF, lược đồ, ảnh thử, sổ nguồn và các lần thu ở hậu trường. Đặt tên theo câu chuyện, tránh mã môn, tên công cụ, đường dẫn và dấu nguồn trên bản đồ. Ghi công theo điều kiện của từng tài sản.
- Nếu đã có dự án, đọc `film.json` và biên bản `.viet-story/qa/film.json` nếu có. Dựng tiếp bằng đúng các lựa chọn đang dùng. Bảo toàn bản giao cũ cho tới khi bản mới vượt kiểm tra.

## Từ tài liệu tới cảnh

1. Đọc nguồn được giao. Tìm bản gốc hoặc nguồn đáng tin khi có dữ kiện phải kiểm chứng. Chọn hướng dẫn theo chủ đề trong [Nguồn và góc kể](references/topics.md). Đánh dấu nhận định, minh họa hư cấu, địa điểm gần đúng và điều còn tranh luận. Giữ đường dẫn, trang hoặc câu gốc trong `sources`, nối từng cảnh bằng `refs`.
2. Chọn một người hư cấu, vật nhỏ, địa điểm hoặc quyết định để dẫn chuyện. Viết câu hỏi mở, bước ngoặt, nguyên nhân, hệ quả và cảnh kết quay về chi tiết đầu. Theo [Đạo diễn và nhịp phim](references/direction.md) khi soạn cảnh, chuyển động và tiếng.
3. Chọn mẫu gần nhất, thay hẳn câu chuyện bằng nội dung người dùng. Một cảnh cần có hành động hoặc bằng chứng mới. Dùng bản đồ khi vị trí giúp hiểu sự kiện. Dùng mô phỏng có chọn lọc, đồ thị có đơn vị và hồi tưởng có mục đích. Nếu mẫu thiếu đạo cụ hay bối cảnh quyết định, tạo hình mới theo hướng dẫn mở rộng. Tránh lặp năm cảnh có sẵn suốt một phim dài.
4. Viết từng nhịp ở `lines`, giữ chính tả trong phụ đề, dùng `pronounce` cho tên khó đọc và ` / ` để đổi cụm chữ. Chừa giây suy nghĩ trước khi giải thích. Xem [Định dạng kịch bản](references/script.md) khi viết JSON hoặc thêm loại cảnh.
5. Chạy bản thử, chỉnh cảnh, căn giọng rồi xuất theo quy trình dưới đây. Công cụ vẽ và phối âm từ kịch bản. Việc thẩm định nguồn, viết lời và quyết định cách kể thuộc người dựng.

## Thực hiện

Tìm đường dẫn thật của skill từ tệp đang đọc. `FILM` dưới đây là đường dẫn tuyệt đối tới `scripts/film.py`, `P` là thư mục dự án, `PY` là trình Python trong môi trường riêng. Thay các ký hiệu bằng giá trị tương ứng, đặt đường dẫn có khoảng trắng trong dấu nháy. Dùng CPython 3.12, ưu tiên môi trường đã cài. Xem [Cài đặt và xử lý lỗi](references/production.md) nếu cần lệnh cho hệ điều hành và danh sách kiểm tra đầy đủ.

```text
PY FILM init P --example demo
PY FILM lint P
PY FILM doctor --voice
PY FILM board P
PY FILM narrate P
PY FILM render P --width 1920
PY FILM verify P
```

- `init` chỉ dùng cho dự án mới. Chọn `demo` (xã hội), `history`, `book`, `quran` hoặc `bible`. Biên tập `P/film.json` trước `lint`. Tệp mẫu là phim ngắn chạy được, không phải nội dung mặc định để giao cho người dùng.
- Cài `scripts/requirements-voice.txt` cho bản có lời. Với bảng hình hoặc nháp im tiếng, `scripts/requirements.txt` là đủ. Chạy `maps P` trước khi dựng nếu kịch bản yêu cầu lớp `detail`. Các bản đồ cơ bản dùng địa hình có sẵn.
- Mở ảnh `P/.viet-story/qa/board-*.jpg`. Khi cần kiểm tra nhịp máy, chạy `animatic P`. Bản này có nhãn nháp. Với phim dài, thử một đoạn đại diện trong dự án phụ rồi dùng lại cùng giọng, phông và bảng màu. Đo thời lượng thật với `narrate` trước khi chốt.
- So chữ, nghe lại tên, số, câu mở đầu và mọi cảnh bị cảnh báo. Lời nhận dạng chỉ để tham khảo. Kiểm tra các cú cắt, đoạn giữ, bản đồ và kết phim ở tốc độ thật. Khi đổi nội dung, chạy lại cùng lệnh để dùng bộ đệm. Nếu thiếu mô hình, tìm bản đã lưu hoặc cài đúng phụ thuộc. Không giao bản im tiếng dưới tên bản có lời.
- Giao `P/film.mp4`, ghi ngắn thời lượng, thông số đã kiểm, mọi giới hạn còn lại và nghĩa vụ ghi công chưa thể hiện trong phim. Chỉ xuất bản lên mạng khi người dùng yêu cầu việc đó. Đọc [Nguồn tài sản đi kèm](references/credits.md) trước khi phát hành công khai.
