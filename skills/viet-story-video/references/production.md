# Cài đặt, dựng và kiểm tra

## Chọn môi trường

Đã thử trên Windows với CPython 3.12, CPU, không cần GPU. Dùng đường dẫn thật tới thư mục chứa `SKILL.md`. Nếu làm nhiều phim, dùng lại một môi trường cho skill. Lần đầu cần mạng để cài thư viện và tải hai mô hình từ Hugging Face. Chừa vài GB cho thư viện, mô hình và bộ đệm, cộng dung lượng của từng phim. Dùng `pip check` để xác định xung đột. Gói `imageio-ffmpeg` cung cấp FFmpeg trên các nền tảng có bản dựng tương ứng.

**PowerShell** sau khi cài skill vào thư mục người dùng. Thay biến `$Skill` nếu Codex cài ở nơi khác. Chạy từ thư mục làm việc chứa các dự án video.

```powershell
$Skill = Join-Path $HOME ".agents/skills/viet-story-video"
if (-not (Test-Path -LiteralPath "$Skill/SKILL.md")) {
    $Skill = Join-Path $HOME ".codex/skills/viet-story-video"
}
$Film = Join-Path $Skill "scripts/film.py"
py -3.12 -m venv .venv-video
$Python = (Resolve-Path ".venv-video/Scripts/python.exe").Path
& $Python -m pip install -r "$Skill/scripts/requirements-voice.txt"
& $Python -m pip check
& $Python $Film doctor --voice
& $Python $Film init "./phim-dau" --example demo
& $Python $Film lint "./phim-dau"
& $Python $Film board "./phim-dau"
& $Python $Film render "./phim-dau" --width 1280
& $Python $Film verify "./phim-dau"
```

**Giữ dấu trên Windows.** Ưu tiên ghi trực tiếp `film.json` với UTF-8. PowerShell cũ có thể thay chữ có dấu bằng dấu hỏi trước khi truyền sang Python. Nếu thật sự cần dùng đường ống văn bản, đặt các biến dưới đây trước khi gửi chuỗi. Sau đó mở lại JSON và xem bảng hình. Đổi bảng mã sau khi đã mất ký tự không khôi phục được chữ cũ.

```powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = $OutputEncoding
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"
```

**macOS hoặc Linux** với Python 3.12 và các gói nhị phân tương thích.

```sh
skill="$HOME/.agents/skills/viet-story-video"
[ -f "$skill/SKILL.md" ] || skill="$HOME/.codex/skills/viet-story-video"
film="$skill/scripts/film.py"
python3.12 -m venv .venv-video
py=".venv-video/bin/python"
"$py" -m pip install -r "$skill/scripts/requirements-voice.txt"
"$py" -m pip check
"$py" "$film" doctor --voice
"$py" "$film" init "./phim-dau" --example demo
"$py" "$film" lint "./phim-dau"
"$py" "$film" board "./phim-dau"
"$py" "$film" render "./phim-dau" --width 1280
"$py" "$film" verify "./phim-dau"
```

Khi chạy trực tiếp từ repo, đặt đường dẫn skill bằng `./skills/viet-story-video`. Nếu có `CODEX_HOME` tùy chỉnh, tìm trong thư mục `skills` bên dưới nó. Nếu chỉ cần xem nháp, thay `requirements-voice.txt` bằng `requirements.txt`, dùng `doctor` và `animatic`. Không cần cài phụ thuộc cho `init` và `lint`.

## Trình tự sản xuất

| Lệnh sau `film.py` | Kết quả |
|---|---|
| `init P --example history` | Chép mẫu ra `P/film.json` và từ chối ghi đè. Đổi nội dung trước khi dựng phim riêng. |
| `lint P` | Kiểm tra cấu trúc, nguồn gắn cảnh, câu, tên, số, đường dẫn và ước lượng độ dài. Không chứng thực dữ kiện. |
| `maps P` | Tải một lần lớp `detail` đã chọn. Các mẫu mặc định không cần lệnh này. |
| `board P` | Tối đa 12 khung mỗi tấm trong `.viet-story/qa`. Thêm `--voiced` để dùng mốc đọc thật. |
| `animatic P` | `P/animatic.mp4` nháp có nhãn, lời canh ước lượng, không có giọng. |
| `narrate P --tries 3` | Tạo hoặc đọc lại các take, chọn lượt khớp lời, căn âm tiết, phối âm, lưu `qa/edit.json` và `qa/edit.srt` bên trong `.viet-story`. |
| `render P --width 1920` | Tự làm cả bước thu và kiểm tra, xuất `P/film.mp4` có chương. Chiều rộng có thể là 640, 960, 1280 hoặc 1920. |
| `verify P` | So mã băm, giải mã mọi khung hình và tiếng, kiểm tra đồng hồ, số mẫu, mốc chữ và mức âm. Thêm `--draft` cho bản nháp. |
| `prune P` | Xem dung lượng đoạn hình và bản phối cũ có thể bỏ. `--apply` chỉ dọn các đoạn cũ đã xác định thuộc bộ đệm. Giữ nguyên nguồn, take, bản đồ, đoạn đang dùng và thành phẩm. |

Tránh chạy hai lượt dựng đồng thời trong cùng thư mục. Khi gián đoạn, chạy lại cùng lệnh. Mỗi đoạn MP4 và FLAC được chốt bằng mã băm. Cảnh có thay đổi và phần chuyển tiếp kế sau được tính lại. Chương trình truyền khung hình trực tiếp sang FFmpeg, không ghi hàng vạn PNG. Nếu bản MP4 đích bị thay bằng tệp khác, hãy lưu sang dự án riêng. Chỉ dùng `--replace` khi được phép ghi đè tệp đó.

## Kiểm soát tiếng và chữ

CPython 3.12 và VieNeu 3.8.7 chạy CPU với preset có sẵn. Từng câu đọc có lời đệm ở hai đầu để tránh hụt phụ âm đầu hoặc cuối. Căn Viterbi CTC trên dạng phát âm, cắt lời đệm ở khoảng nghỉ, lọc dải trầm rồi nắn nhịp bằng `atempo`. Mỗi từ hiển thị giữ dải âm tiết tương ứng. Kịch bản là chuẩn chính tả.

- Khi nghe thấy câu đệm hoặc mất chữ, chia lại câu và chọn take khác. `--tries` cho phép 1–8 lượt, dừng sớm khi đủ khớp. Muốn buộc thu khác, tăng `take` riêng ở câu đó. Nếu chỉ đổi `pause` thì có thể dùng lại bản đọc.
- `qa/edit.json` nằm dưới `P/.viet-story`. Xem `cuts[].edit.lines[]` để tra `text`, `heard`, `score`, `take`, `key`, thời gian `a` và `b`. Nghe bản `voices/<key>.flac`, sau đó nghe cả chuyển cảnh. Điểm thấp gợi ý nơi phải nghe, không phải bằng chứng rằng lời sai. Tên riêng và khác biệt vùng miền có thể làm nhận dạng sai.
- `qa/edit.srt` là phụ đề kiểm tra. MP4 đã có phụ đề trên hình. Tránh đặt bản SRT tự tải cạnh MP4 gây chồng chữ. Chỉ giao thêm SRT khi được yêu cầu.
- Để giữ đúng bản đọc khi chuyển máy, lưu bản dự án, tệp nguồn do mình có quyền dùng, bộ `.viet-story/voices` và phiên bản thư viện tương ứng. Khi cần, chép FLAC đã chốt vào thư mục `audio`, dùng `audio` trong từng câu và kiểm lại thời gian sau căn. Cùng preset vẫn có thể khác chút ít giữa phiên bản hoặc phần cứng.
- Nếu cache mô hình đã đầy đủ, có thể đặt biến môi trường `HF_HUB_OFFLINE=1`. Khi gặp lỗi thiếu mô hình, bỏ biến này để tải phần thiếu. Lệnh `doctor --voice` kiểm tra gói và CPU, chưa xác nhận rằng trọng số đã tải xong.

## Kiểm tra lần cuối

1. Kiểm chứng tên, mốc, bản dịch, số học, đơn vị, định vị, quyền tư liệu. Mở bảng hình ở kích cỡ màn hình điện thoại, tìm chữ nhỏ, dấu tiếng Việt bị thiếu, nền đè chữ hay tiêu đề lộ đáp án.
2. Xem clip thật tại mở đầu, cả hai phía mỗi chuyển cảnh khó, giữa chương, mọi câu hỏi và phần kết. Giữ máy chuyển động êm, bàn tay tiếp xúc với vật, đường chân trời liền mạch và chữ không rung. Với đồ thị, đọc giá trị cuối và kiểm tra thang bắt đầu từ 0.
3. Nghe tốc độ thường. Đảm bảo số liệu và câu hỏi rõ ở âm lượng thấp. Kiểm tra đầu cuối nhịp không có tiếng tách, lời đệm, câu hụt, khoảng nghỉ vô ý hoặc nhạc lấn giọng.
4. Mặc định MP4 H.264 yuv420p BT.709, 30 fps, AAC stereo 48 kHz, ưu tiên phát trực tuyến bằng faststart. Mỗi khung hình ứng với 1.600 mẫu mỗi kênh. Bộ dựng cho phép phần đệm cuối AAC đến 1.024 mẫu. Mục tiêu phối của gói quanh −15,5 LUFS, đỉnh thực dưới −1 dBTP. Đánh giá cảnh báo trong `qa/film.json` trước khi giao.
5. Nếu đổi kịch bản hay thay tệp nguồn, chạy `render` lại. `verify` kiểm tra đúng tệp MP4 và kịch bản đã dựng. Việc thay ảnh tại chỗ chỉ được kết nạp qua lượt dựng mới.
