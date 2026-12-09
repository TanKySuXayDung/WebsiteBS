/* =====================================================================
   DỮ LIỆU: CUNG CẤP CDE (Môi trường dữ liệu chung chuẩn ISO 19650)
   ---------------------------------------------------------------------
   Chỉnh giới thiệu, chi tiết và thêm/xóa các video hướng dẫn CDE tại
   http://127.0.0.1:8090/ (mục Cung cấp CDE) hoặc sửa trực tiếp tại đây.
   ===================================================================== */

window.DATA.cde = {
  tieuDe: "Giải pháp Cung cấp & Triển khai CDE (Common Data Environment)",
  loginUrl: "https://lachongcde.com/Login",
  moTaNgan: "Môi trường Dữ liệu Chung chuẩn ISO 19650 – tập trung toàn bộ mô hình BIM, bản vẽ, hồ sơ pháp lý và quy trình phê duyệt trên một nền tảng duy nhất.",
  anh: "assets/images/Model.png",
  gioiThieu: "CDE (Common Data Environment – Môi trường dữ liệu chung) là trung tâm lưu trữ, quản lý và cộng tác dữ liệu duy nhất cho toàn bộ vòng đời dự án xây dựng theo tiêu chuẩn ISO 19650 và hướng dẫn áp dụng BIM tại Việt Nam.\n\nBIMTECH cung cấp trọn gói giải pháp CDE linh hoạt: từ thiết lập không gian làm việc, phân quyền theo vai trò (Chủ đầu tư, Ban QLDA, Tư vấn thiết kế, Tư vấn giám sát, Nhà thầu thi công) đến quy trình kiểm duyệt hồ sơ đa cấp, xem trực tuyến mô hình 3D / bản vẽ PDF và đồng bộ dữ liệu vận hành BIM–GIS.",
  chiTiet: [
    {
      tieuDe: "Cấu trúc 4 vùng dữ liệu chuẩn ISO 19650",
      moTa: "Phân tách rõ WIP (Đang thực hiện) → Shared (Chia sẻ phối hợp) → Published (Đã phê duyệt phát hành) → Archived (Lưu trữ lịch sử), tránh dùng nhầm phiên bản bản vẽ cũ.",
      icon: "fas fa-folder-tree",
    },
    {
      tieuDe: "Phân quyền chặt chẽ & Nhật ký truy vết",
      moTa: "Kiểm soát chi tiết quyền xem, tải, bình luận, phê duyệt theo từng thư mục và từng đơn vị tham gia; mọi thao tác cập nhật phiên bản đều được ghi nhật ký đầy đủ.",
      icon: "fas fa-user-shield",
    },
    {
      tieuDe: "Xem trực tuyến 3D BIM & Hồ sơ tại chỗ",
      moTa: "Xem mô hình IFC/3D, bản vẽ PDF, bóc tách thuộc tính cấu kiện và gắn ghi chú lỗi (Issue / BCF) trực tiếp trên trình duyệt mà không cần cài phần mềm nặng.",
      icon: "fas fa-cube",
    },
    {
      tieuDe: "Triển khai linh hoạt Cloud hoặc Nội bộ",
      moTa: "Hỗ trợ triển khai trên Cloud riêng hoặc máy chủ nội bộ (On-Premise) của Ban QLDA/Doanh nghiệp đảm bảo bảo mật dữ liệu dự án trọng điểm.",
      icon: "fas fa-server",
    },
  ],
  loiIch: [
    "Loại bỏ tình trạng thất lạc file, gửi nhầm bản vẽ qua chat/email rời rạc",
    "Rút ngắn thời gian trình – duyệt – phản hồi hồ sơ giữa Chủ đầu tư, Tư vấn và Nhà thầu",
    "Quản lý lịch sử phiên bản minh bạch, dễ dàng truy xuất khi kiểm tra hoặc quyết toán",
    "Sẵn sàng kết nối dữ liệu hoàn công sang nền tảng quản lý vận hành BIM–GIS",
  ],
  videos: [],
};
