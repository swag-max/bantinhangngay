# Bản tin hằng ngày (chạy độc lập trên GitHub)

Mỗi ngày lúc **7:00 sáng giờ Việt Nam**, GitHub tự chạy script lấy tin từ RSS VnExpress và Tuổi Trẻ, (tùy chọn) nhờ Claude tóm tắt, rồi cập nhật `news.json`. Trang `index.html` hiển thị kết quả cho bạn đọc ở bất kỳ thiết bị nào.

## Cài đặt (khoảng 5 phút)

1. Tạo tài khoản GitHub (miễn phí) và tạo một repository **public** mới, ví dụ `ban-tin`.
2. Tải toàn bộ các file trong thư mục này lên repository (giữ nguyên cấu trúc, gồm cả thư mục `.github` và `scripts`).
3. Vào **Settings → Pages**, mục *Build and deployment*: chọn **Deploy from a branch**, nhánh `main`, thư mục `/ (root)`, bấm Save.
4. (Tùy chọn, để có AI tóm tắt) Vào **Settings → Secrets and variables → Actions → New repository secret**, tên `ANTHROPIC_API_KEY`, dán API key lấy từ console.anthropic.com. Bỏ qua bước này thì bản tin dùng phần mô tả có sẵn trong RSS.
5. Vào tab **Actions**, chọn *Cập nhật bản tin hằng ngày* → **Run workflow** để chạy lần đầu.
6. Sau 1–2 phút, mở `https://TÊN-GITHUB.github.io/ban-tin/` để xem bản tin.

## Tùy chỉnh

- **Đổi giờ nhận tin**: sửa dòng `cron` trong `.github/workflows/daily-news.yml`. Giờ tính theo UTC, trừ 7 tiếng so với giờ Việt Nam (ví dụ 6:30 sáng VN = `30 23 * * *`).
- **Đổi chủ đề / báo**: sửa danh sách `FEEDS` trong `scripts/fetch_news.py`.
- **Số tin mỗi chủ đề**: sửa `PER_SOURCE`.

## Lưu ý

- GitHub có thể chạy trễ vài phút so với giờ hẹn. Repo không hoạt động suốt 60 ngày có thể bị GitHub tạm dừng lịch, khi đó chỉ cần bấm Run workflow lại.
- Nếu một địa chỉ RSS đổi, script chỉ báo lỗi ở mục đó và vẫn chạy tiếp các mục còn lại.
- Nội dung thuộc về các báo gốc; trang chỉ hiển thị tiêu đề, tóm tắt ngắn và liên kết.
