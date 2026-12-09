/* =====================================================================
   MENU CHÍNH — sửa ở đây, tất cả các trang tự cập nhật
   ---------------------------------------------------------------------
   text  : chữ hiển thị
   href  : đường dẫn (tính từ thư mục gốc), có thể kèm #id để nhảy tới mục
   sub   : (không bắt buộc) danh sách menu con
   button: true  -> hiển thị dạng nút nổi bật
   ===================================================================== */

window.MENU = [
  { text: "Trang chủ", href: "index.html" },

  { text: "Giới thiệu", href: "gioi-thieu.html", sub: [
    { text: "Tổng quan", href: "gioi-thieu.html#tong-quan" },
    { text: "Tầm nhìn – Sứ mệnh – Giá trị", href: "gioi-thieu.html#tam-nhin" },
    { text: "Năng lực nhân sự", href: "gioi-thieu.html#nhan-su" },
    { text: "Chứng chỉ & Hồ sơ năng lực", href: "gioi-thieu.html#ho-so" },
  ]},

  { text: "Giải pháp BIM", href: "giai-phap-bim.html", sub: [
    { text: "Cung cấp CDE (Giới thiệu & Video)", href: "cung-cap-cde.html" },
    { text: "Tư vấn & triển khai BIM", href: "giai-phap-bim.html#trien-khai" },
    { text: "BIM Kiến trúc – Kết cấu – MEP", href: "giai-phap-bim.html#mo-hinh" },
    { text: "BIM Coordination & Clash Detection", href: "giai-phap-bim.html#phoi-hop" },
    { text: "BIM 4D / 5D", href: "giai-phap-bim.html#bim-4d5d" },
    { text: "Scan to BIM", href: "giai-phap-bim.html#scan-to-bim" },
    { text: "BIM Management", href: "giai-phap-bim.html#quan-ly" },
    { text: "Đào tạo & chuyển giao", href: "giai-phap-bim.html#dao-tao" },
  ]},

  { text: "Phần mềm", href: "phan-mem.html" },
  { text: "Thư viện", href: "thu-vien.html" },
  { text: "Dự án", href: "du-an.html" },
  { text: "Tin tức", href: "tin-tuc.html" },
  { text: "Đối tác", href: "doi-tac.html" },
  { text: "Liên hệ", href: "lien-he.html", button: true },
];
