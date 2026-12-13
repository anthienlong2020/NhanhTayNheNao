# NhanhTayLeMat – Game nối hình (bản web)

Bản chơi thử: https://claude.ai/artifact/Hy3WTBWzAVV6HD8mD1KJEv (riêng tư của L)

## Cấu trúc
- `index.html` – BẢN CHẠY: mở bằng trình duyệt bất kỳ (máy tính, điện thoại). 1 file duy nhất, không cần mạng.
- `logic.js` – phần LOGIC thuần (tạo bàn luôn giải được, tìm đường ≤2 lần rẽ có đi vòng ngoài bàn, gợi ý, kiểm tra hết nước, xáo trộn giữ giải được, hình dạng bàn).
- `ui.html` – phần GIAO DIỆN (khuôn, chỗ `/*__LOGIC__*/` sẽ được chèn logic.js).
- `build.js` – ghép: `node build.js .` → `dist/index.html` (chép ra `index.html` ở gốc).
- `test_logic.js` – test logic: `node test/test_logic.js ./src/logic.js` (phải in ALL PASS).
- `test_ui.py` – chạy thử giao diện bằng Playwright + Chrome.

## Luật chơi
- Chạm 2 ô cùng hình, nối được bằng đường tối đa 3 đoạn thẳng (≤2 lần rẽ), đường được đi vòng ra ngoài mép bàn → 2 ô biến mất, lộ dần ảnh nền.
- Hết nước: tự xáo lại (vẫn đảm bảo giải được). Gợi ý: 3 lượt/ván.
- Cài đặt: kích thước bàn, hình dạng (chữ nhật, kim tự tháp, kim cương, tròn, tim, sao), tải ảnh riêng (N ảnh → 2N ô; thiếu thì lặp lại hoặc bù ảnh mặc định), ảnh nền riêng. Ảnh lưu trong trình duyệt.

## Việc tiếp theo (gợi ý)
- Điểm số/bảng xếp hạng, âm thanh, cấp độ có giới hạn thời gian.
- Trên 100 yêu cầu mới làm app riêng iOS/Android.
