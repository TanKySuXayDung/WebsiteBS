/* =====================================================================
   DỮ LIỆU: DỰ ÁN BIM GIS 3D & DỰ ÁN TRỌNG ĐIỂM (trang bim-gis-3d.html)
   ---------------------------------------------------------------------
   - Danh sách dự án 3D công khai cũng được tự động đồng bộ thêm từ
     bimgis/published/projects.json khi trang mở qua HTTP/HTTPS.
   - Phần duAnTrongDiem hiển thị các dự án BIM-GIS trọng điểm trước khu vực
     bảo mật riêng.
   - Phần duAnBaoMat KHÔNG lưu tên dự án mật công khai, chỉ lưu cấu hình
     mô tả cơ chế bảo mật và cách truy cập cho đơn vị được cấp quyền.
   ===================================================================== */

window.DATA.bimGisFallback = [
  {
    id: "vinh-hy",
    name: "Vĩnh Hy",
    model_count: 1,
    created_at: "2026-12-08T12:08:06.078444+00:00",
    moTa: "Mô hình công trình hạ tầng khu vực Vĩnh Hy tích hợp trên nền bản đồ địa hình 3D CesiumJS.",
    heToaDo: "WGS84 / VN-2000",
  },
  {
    id: "mac-dinh",
    name: "Dự án tổng hợp (Tan)",
    model_count: 5,
    created_at: "2026-12-08T11:40:54.0218762Z",
    moTa: "Tổ hợp 5 mô hình BIM/IFC trực quan hóa trên nền GIS 3D với ghim vị trí và thuộc tính đối tượng.",
    heToaDo: "WGS84 / VN-2000",
  },
];

window.DATA.bimGisTrongDiem = [
  {
    tieuDe: "Tuyến giao thông & Nút giao tích hợp BIM–GIS",
    khuVuc: "Hạ tầng giao thông",
    nhan: "Trọng điểm",
    moTa: "Liên thông mô hình đường, cầu, thoát nước từ Civil 3D & Revit lên bản đồ 3D phục vụ rà soát hướng tuyến và mặt bằng.",
    duAnId: "vinh-hy",
    thongTin: ["IFC / GLB 3D", "Hệ tọa độ VN-2000", "Thuộc tính BIM đầy đủ"],
  },
  {
    tieuDe: "Khu phức hợp công trình đa hạng mục",
    khuVuc: "Dân dụng & Hạ tầng kỹ thuật",
    nhan: "Trọng điểm",
    moTa: "Hiển thị đồng thời nhiều mô hình IFC trên cùng một dự án, bật/tắt theo lớp dữ liệu, cắt mặt và kiểm tra cao độ thực tế.",
    duAnId: "mac-dinh",
    thongTin: ["5 mô hình thành phần", "Ghim vị trí 3D", "Chỉ xem (Read-only) trên Web"],
  },
];

window.DATA.bimGisBaoMat = {
  tieuDe: "Dự án Bảo mật & Phân quyền riêng",
  moTa: "Các dự án trọng điểm quy mô lớn, dự án vốn đầu tư công hoặc hồ sơ có yêu cầu bảo mật cao của chủ đầu tư và cơ quan quản lý nhà nước không được công khai trên danh sách chung.",
  dacDiem: [
    {
      icon: "fas fa-lock",
      tieuDe: "Tách biệt khỏi kho công khai",
      moTa: "Dữ liệu mô hình của dự án bảo mật không đưa lên danh sách công khai trên GitHub Pages mà lưu tại kho riêng hoặc máy chủ nội bộ.",
    },
    {
      icon: "fas fa-key",
      tieuDe: "Truy cập theo mã / đường dẫn riêng",
      moTa: "Chỉ chủ đầu tư, tư vấn giám sát hoặc cơ quan quản lý được cấp mã dự án / đường dẫn riêng mới mở được mô hình.",
    },
    {
      icon: "fas fa-eye-slash",
      tieuDe: "Chế độ chỉ xem, khóa tải dữ liệu gốc",
      moTa: "Người xem trên trình duyệt chỉ thao tác xoay, đo, kiểm tra thuộc tính và mặt cắt; không cho phép tải xuống file nguồn thiết kế.",
    },
  ],
};
