# Tài sản, mô hình và ghi công

## Đi kèm gói cài

- Chương trình, hoạt họa theo lớp, nhân vật hư cấu, giai điệu và hiệu ứng tổng hợp được viết cho quy trình này. Điều khoản MIT của dự án áp dụng cho các phần do dự án tạo. Các tác phẩm được dẫn, phông chữ, mô hình và tài sản người dùng vẫn có điều khoản riêng.
- Be Vietnam Pro SemiBold và ExtraBold của The Be Vietnam Pro Project Authors. Xem [giấy phép OFL](../assets/fonts/OFL-BeVietnamPro.txt) và [nguồn phông](https://github.com/google/fonts/tree/main/ofl/bevietnampro).
- Lora Italic của The Lora Project Authors. Xem [giấy phép OFL](../assets/fonts/OFL-Lora.txt) và [nguồn phông](https://github.com/google/fonts/tree/main/ofl/lora). Giữ hai tệp giấy phép khi phân phối lại bộ phông.
- `assets/terrain.jpg` là lớp địa hình [Natural Earth I with Shaded Relief and Water](https://www.naturalearthdata.com/downloads/50m-raster-data/50m-natural-earth-1/), tỉ lệ nguồn 1∶50 triệu, phiên bản 3.2.0, hạ về 8192 × 4096. [Natural Earth công bố dữ liệu thuộc phạm vi công cộng](https://www.naturalearthdata.com/about/terms-of-use/). Có thể ghi “Nền địa hình từ Natural Earth” ở cuối phim.
- [Gói raster gốc](https://naturalearth.s3.amazonaws.com/50m_raster/NE1_50M_SR_W.zip) có SHA-256 `9e85417223414bbed425aea5dca0f0b4c5661fc94d4f14494140a21a08dfa450`. Hình chiếu đầu vào là kinh vĩ độ đều. Chương trình tính lại phép chiếu khi dựng.

## Tải lúc chạy

- Giọng đọc từ [VieNeu v3 Turbo](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo) của Phạm Nguyễn Ngọc Bảo, preset mặc định Thiện Minh. [Mã VieNeu](https://github.com/pnnbao97/VieNeu-TTS). Bản mẫu dùng giọng tổng hợp, không phải bản thu của một nhân vật được kể. Chỉ dùng giọng và bản thu mà người dựng có quyền sử dụng.
- Căn thời gian bằng [wav2vec2 tiếng Việt, bản ONNX của XDcobra](https://huggingface.co/XDcobra/wav2vec2-large-xlsr-53-vietnamese-ONNX), tệp `vocab.json` và `onnx/model_int8.onnx`. Không đưa bản ghi nhận dạng tự động lên màn hình thay lời đã duyệt.
- Chỉ khi yêu cầu `detail` và chạy `maps`, chương trình tải các ô [Blue Marble của NASA](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/) tháng 8 năm 2004 qua [dịch vụ GIBS](https://www.earthdata.nasa.gov/data/tools/gibs). Dùng ghi công cuối phim hoặc mô tả theo hướng dẫn của nguồn, chẳng hạn “Địa hình bổ sung · NASA Earth Observatory, Blue Marble, 08/2004”. Đặt tên nguồn ngoài khung bản đồ đang kể. Không gắn logo hay ngụ ý đơn vị cung cấp bảo trợ.
- Các thư viện Python và FFmpeg được cài riêng. Gói này không phân phối chương trình FFmpeg, trọng số mô hình hoặc bộ nhớ đệm của người dựng.

## Trước khi chia sẻ

1. Đối chiếu quyền riêng cho từng ảnh, đoạn phim, âm thanh, bìa sách và bản dịch. Một trang công khai chưa đủ chứng minh quyền tái sử dụng. Ưu tiên tư liệu tự tạo, phạm vi công cộng hoặc có giấy phép phù hợp với mục đích phát hành.
2. Lưu nguồn, tác giả, tên tác phẩm, liên kết, phiên bản giấy phép, thay đổi đã làm và phạm vi được phép trong dữ liệu dự án. Đưa các mục cần công bố vào thẻ ghi công hoặc mô tả theo đúng điều khoản. Tôn trọng điều kiện chia sẻ tương tự và hạn chế thương mại khi áp dụng.
3. Xem lại khung hình và siêu dữ liệu. Loại đường dẫn cục bộ, tên lớp, mã người học, thông tin tài khoản, dấu công cụ và dữ liệu không phục vụ khán giả. Nếu cần tài sản khác để tránh làm sai điều kiện ghi công, thay bằng minh họa mới.
4. Nguồn cho từng kịch bản mẫu xem [hướng dẫn chủ đề](topics.md) và `sources` ngay trong JSON. Không tự động xuất sổ nguồn hay trang PDF kèm phim.
