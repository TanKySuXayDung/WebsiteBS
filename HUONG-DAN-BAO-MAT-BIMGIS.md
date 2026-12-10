# HƯỚNG DẪN BẢO MẬT MÔ HÌNH BIM-GIS (Mức 3: Firebase + Cloudflare)

Mục tiêu: kiểm soát **ai được xem dự án nào**, dùng chính tài khoản Firebase của
phần mềm BSVN. Dự án công khai vẫn để trên GitHub Pages (miễn phí); dự án bảo mật
nằm trong Cloudflare R2 (private), chỉ tải được sau khi đăng nhập và có quyền.

## Cách hoạt động
1. Dự án **công khai** → như hiện tại, trên GitHub Pages.
2. Dự án **bảo mật** → file `.glb`/`properties.json` nằm trong **R2 private**.
3. Một **Cloudflare Worker** (`bimgis-guard`) đứng trước R2: bắt **đăng nhập Firebase**,
   kiểm tra tài khoản có trong danh sách quyền của dự án không, rồi mới trả file.
4. Phân quyền **từng dự án theo từng tài khoản** (lưu trong Firebase Realtime DB).

```
Người xem → đăng nhập Firebase → (token) → Worker bimgis-guard
   → kiểm tra quyền (Firebase DB) → lấy file từ R2 private → trả về
```

---

## PHẦN BẠN LÀM (tự tạo khoá bí mật — KHÔNG gửi vào chat, KHÔNG commit lên GitHub)

### A. Tạo bucket R2
1. Cloudflare → **R2** → **Create bucket**, đặt tên ví dụ `bimgis-secure` (để **private**).
2. (Sau này) phần mềm sẽ đẩy dự án mật vào bucket theo cấu trúc `<mã-dự-án>/...`
   (ví dụ `cau-do-dua/model.glb`). Mình sẽ thêm chế độ "publish bảo mật → R2 private"
   vào phần mềm khi bạn cần.

### B. Triển khai Worker
1. Cài Node.js, rồi: `npm i -g wrangler` và `wrangler login`.
2. Vào thư mục `scripts/cf-worker`, mở **wrangler.toml**, điền:
   - `account_id` (Cloudflare → Workers, cột bên phải).
   - `bucket_name` đúng tên bucket đã tạo.
3. Đặt các khoá bí mật (gõ trong terminal, giá trị KHÔNG hiện ra màn hình):
   ```
   wrangler secret put FIREBASE_API_KEY
   wrangler secret put FIREBASE_DB_URL      # dạng https://<project>.firebaseio.com
   wrangler secret put ALLOW_ORIGIN         # tùy chọn: https://bimtechvn.com
   ```
4. `wrangler deploy` → nhận URL dạng `https://bimgis-guard.<tên>.workers.dev`.
   **Gửi URL này cho mình** (URL công khai, không phải khoá bí mật).

### C. Danh sách quyền (Firebase Realtime DB)
Thêm nhánh `bimgisAccess`, mỗi dự án liệt kê tài khoản được xem:
```
bimgisAccess/
  cau-do-dua/
    <uid-hoặc-email>: true
  duong-tinh-377/
    <uid-hoặc-email>: true
```
- Dùng **uid** (chắc nhất) hoặc **email** (thay dấu `.` bằng `,`, ví dụ
  `a,b@gmail,com`).
- Nên đặt **DB rules** cho `bimgisAccess` chỉ cho đọc khi đã đăng nhập.

### D. Bật đăng nhập web cho Firebase
1. Firebase Console → **Authentication** → bật **Email/Password** (nếu chưa).
2. **Authorized domains**: thêm `bimtechvn.com`.

---

## PHẦN MÌNH LÀM TIẾP (sau khi bạn xong A–D và gửi URL Worker)
1. Thêm cờ vào `projects.json` cho dự án mật:
   `"access": "secure"`, `"guard_base": "https://bimgis-guard.<tên>.workers.dev"`.
2. **Portal**: dự án mật hiện biểu tượng 🔒; bấm vào bật form **đăng nhập Firebase**
   (email + mật khẩu); đăng nhập xong mới mở được.
3. **Viewer 3D**: tải `.glb`/`properties.json` của dự án mật qua Worker kèm token
   (phần này cần **build lại React** — mình sẽ cắm vào mã nguồn để build lần nào cũng có).

---

## NGUYÊN TẮC AN TOÀN
- **Không** đưa token / API key / secret vào chat hay commit lên GitHub.
  Khoá chỉ đặt bằng `wrangler secret` hoặc biến môi trường.
- File mật **không** để trên GitHub hay R2 public — chỉ trong **R2 private** sau Worker.
- Link tải do Worker cấp, đặt thời hạn ngắn (đã bật cache private 5 phút).
- Mỗi lần thêm/bớt người xem: sửa trong `bimgisAccess` trên Firebase DB, không đụng code.
