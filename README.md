# Nhanh tay Nhẹ não – game nối hình (bản web)

Bản chơi thử: https://claude.ai/artifact/Hy3WTBWzAVV6HD8mD1KJEv (riêng tư của L)
GitHub Pages (L tự bật): https://anthienlong2020.github.io/nhanh-tay-le-mat-web/

## Cấu trúc
- `index.html` – BẢN CHẠY, 1 file, không cần mạng.
- `src/logic.js` – logic thuần (bàn giải được, tìm đường ≤2 lần rẽ, gợi ý, xáo, hình dạng bàn, dồn Động đất).
- `src/ui.html` – giao diện (chỗ `/*__LOGIC__*/` chèn logic.js; có bảng dịch VI/EN, SVG các bảng chữ cái, âm thanh, huy hiệu...).
- `build.js` – ghép: `node build.js .` → `dist/index.html` (chép ra `index.html` ở gốc).
- `tools/extract_glyphs.py` – tạo hình vẽ SVG cho các bảng chữ cái từ phông Noto.
- `test/` – `node test/test_logic.js $PWD/src/logic.js` (ALL PASS) và các test Playwright `test_*.py <đường dẫn index.html>`.

## Tính năng
- Trang chủ 4 chế độ: Cổ điển (11 màn), Động đất (7 cấp mở khóa dần), Trí nhớ điên rồ (20 bài Luyện + 8 cấp Thử thách, bài cuối "Nghỉ chơi"), Vượt lên chính mình (màn theo mã, kỷ lục, ảnh khoe).
- Hồ sơ người chơi (nickname + avatar) hiện trên ảnh khoe; chuỗi ngày chơi, huy hiệu.
- Bộ ảnh mặc định + 19 bảng chữ cái (La-tinh, Hy Lạp, Nga, Nhật, Hàn, Hán, Nôm, Ả Rập, Thái, Khmer, Lào, Myanmar, Do Thái, Hindi, Phạn, Tamil, Bengali, Georgia, Armenia). Chạm chữ để xem cách đọc và nghe giọng đọc của máy.
- Âm thanh tạo bằng code (bật/tắt), Cupid dẫn game (giọng máy, có chỗ cắm file giọng Baby Cupid: `CUPID_AUDIO`).
- Tiếng Việt / English, PWA cài ra màn hình chính, giao diện trời xanh mây trắng.

## Việc tiếp theo (gợi ý)
- Thay giọng máy bằng giọng Baby Cupid; ảnh Cupid thật làm avatar.
- Thêm cách đọc cho Thái, Khmer, Hindi...; bảng xếp hạng (L đã hoãn).
