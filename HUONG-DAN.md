# HƯỚNG DẪN CHỈNH SỬA WEBSITE BIMTECH

Website là HTML/CSS/JS thuần, không cần cài đặt gì. Mở file bằng VS Code để sửa,
mở `index.html` bằng trình duyệt (hoặc Live Server) để xem.

## 1. Cấu trúc thư mục

```
BS Website/
├── index.html              Trang chủ
├── gioi-thieu.html         Giới thiệu
├── thiet-ke-tu-van.html    Thiết kế & Tư vấn
├── giai-phap-bim.html      Giải pháp BIM
├── cong-nghe.html          Công nghệ
├── phan-mem.html           Danh mục phần mềm
├── phan-mem/
│   └── tkx-bim-tools.html  Trang chi tiết 1 phần mềm (dùng làm MẪU)
├── thu-vien.html           Thư viện tài liệu
├── du-an.html              Dự án
├── tin-tuc.html            Tin tức & Kiến thức
├── bai-viet/
│   ├── _mau-bai-viet.html  ★ FILE MẪU để viết bài mới
│   └── ra-mat-website-moi.html
├── doi-tac.html            Đối tác
├── lien-he.html            Liên hệ (form tư vấn / báo giá / demo / hỗ trợ)
│
├── data/                   ★ DỮ LIỆU DANH SÁCH – sửa ở đây là đủ
│   ├── du-an.js            Dự án
│   ├── phan-mem.js         Phần mềm
│   ├── thu-vien.js         Tài liệu
│   ├── tin-tuc.js          Tin tức
│   └── doi-tac.js          Logo đối tác
│
├── js/
│   ├── app.js              File nạp chung (danh sách các file JS)
│   ├── config/
│   │   ├── menu.js         ★ MENU CHÍNH
│   │   └── contact.js      ★ Địa chỉ, SĐT, email, mạng xã hội
│   └── components/         Các chức năng (thường không cần sửa)
│       ├── header.js       Vẽ menu
│       ├── footer.js       Vẽ chân trang
│       ├── list.js         Vẽ danh sách thẻ + tìm kiếm + lọc
│       ├── carousel.js     Trượt trang ở trang chủ
│       ├── contact-form.js Gửi form
│       └── tabs.js         Tab ở trang chi tiết phần mềm
│
├── css/
│   ├── main.css            File CSS chung (gộp các file bên dưới)
│   ├── base.css            ★ Màu thương hiệu, font, nút
│   ├── header.css / footer.css / page-hero.css / blocks.css
│   ├── cards.css / list-tools.css / software.css / forms.css / article.css
│   └── home.css            CSS riêng trang chủ (từ style.css cũ)
└── assets/images/          Ảnh
```

## 2. Việc hay làm

| Muốn làm gì | Sửa file nào |
|---|---|
| Thêm / bớt / đổi tên mục menu | `js/config/menu.js` |
| Đổi SĐT, email, địa chỉ, link Facebook… | `js/config/contact.js` (chân trang) + `lien-he.html` |
| Thêm dự án | `data/du-an.js` – copy 1 khối `{ ... }` |
| Thêm phần mềm | `data/phan-mem.js` – copy 1 khối `{ ... }` |
| Thêm tài liệu | `data/thu-vien.js` |
| Thêm logo đối tác | `data/doi-tac.js` |
| Đổi màu chủ đạo | `css/base.css` (phần `:root`) |
| Sửa nội dung một trang | mở đúng file `.html` của trang đó |

**Hiện ở trang chủ:** trong data, thêm `noiBat: true` vào mục muốn hiện.

## 3. Viết bài mới

1. Copy `bai-viet/_mau-bai-viet.html` → đổi tên, ví dụ `bai-viet/bim-la-gi.html`
   (tên file không dấu, nối bằng dấu `-`).
2. Sửa tiêu đề, ngày, danh mục, nội dung trong file đó.
3. Mở `data/tin-tuc.js`, thêm:
   ```js
   {
     tieuDe: "BIM là gì?",
     anh: "assets/images/ten-anh.jpg",
     danhMuc: "Kiến thức BIM",
     moTa: "Mô tả ngắn…",
     link: "bai-viet/bim-la-gi.html",
     ngay: "2026-12-10",
   },
   ```
   Bài mới nhất tự lên đầu.

## 4. Thêm trang chi tiết phần mềm mới

1. Copy `phan-mem/tkx-bim-tools.html` → `phan-mem/ten-san-pham.html`, sửa nội dung
   (các chỗ ghi `[CẬP NHẬT]`).
2. Trong `data/phan-mem.js`, đặt `link: "phan-mem/ten-san-pham.html"`.

## 5. Thêm trang mới hoàn toàn

1. Copy một trang có sẵn gần giống (vd `cong-nghe.html`) → đổi tên.
2. Sửa nội dung giữa `<div id="site-header">` và `<div id="site-footer">`.
3. Thêm vào menu ở `js/config/menu.js`.

## 6. Lưu ý

- Dấu phẩy: mỗi khối `{ ... }` trong file data kết thúc bằng `},`. Thiếu/thừa dấu
  phẩy sai chỗ sẽ làm danh sách không hiện → mở trình duyệt, nhấn F12 xem lỗi.
- Dữ liệu trong `data/thu-vien.js` đang là **mẫu** – thay bằng tài liệu thật.
  Chỉ đăng tài liệu công ty có quyền chia sẻ.
- Ảnh nên nén dưới ~300KB (ví dụ `background.jpg` hiện ~10MB làm web tải chậm).
- Đưa lên mạng: GitHub Desktop → Commit to main → Push origin.
