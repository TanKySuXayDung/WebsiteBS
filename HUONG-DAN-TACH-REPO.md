# Tách repo: mã nguồn PRIVATE, website PUBLIC (miễn phí)

| Repo | Chế độ | Chứa gì |
|---|---|---|
| `WebsiteBS` | **Private** | Toàn bộ thư mục BSVN-WEBSITE (tools, .bat, hướng dẫn...) |
| `bimtechvn-web` | Public | Chỉ bản web tĩnh do GitHub Actions tự đẩy sang — đúng những gì vốn đã hiện trên bimtechvn.com |
| `BSVN-BIMGIS` | **Private** | Mã nguồn BIMGIS (backend, frontend, scripts) |

## Làm một lần (theo đúng thứ tự)

1. **Tạo repo public `bimtechvn-web`** trên GitHub: New repository → tên `bimtechvn-web` → Public → để trống (không tick README).
2. **Tạo token**: Ảnh đại diện → Settings → Developer settings → Personal access tokens → **Fine-grained tokens** → Generate new token
   - Repository access: *Only select repositories* → chọn `bimtechvn-web`
   - Permissions → Repository permissions → **Contents: Read and write**
   - Chọn thời hạn dài nhất có thể, ghi lại ngày hết hạn để gia hạn.
3. **Gắn token vào WebsiteBS**: repo `WebsiteBS` → Settings → Secrets and variables → Actions → New repository secret
   - Name: `DEPLOY_TOKEN` — Secret: dán token vừa tạo.
4. **Chạy `Cap-Nhat-Workflow.bat`** (chép workflow mới vào `.github\workflows`), rồi **chạy `Day-Website-Len-GitHub.bat`**. Vào tab Actions của WebsiteBS, đợi job *publish-public-repo* xanh → repo `bimtechvn-web` sẽ có nội dung web.
5. **Chuyển tên miền sang repo mới**:
   - `WebsiteBS` → Settings → Pages → xóa Custom domain (Remove).
   - `bimtechvn-web` → Settings → Pages → Source: *Deploy from a branch* → `main` / `(root)` → Save → Custom domain: `bimtechvn.com` → Save → tick *Enforce HTTPS* khi hiện.
   - DNS **không cần đổi** (vẫn trỏ về GitHub Pages của tài khoản).
6. **Chuyển `WebsiteBS` sang Private**: Settings → General → Danger Zone → Change visibility → Private.
7. **Lưu mã nguồn BIMGIS**: tạo repo **Private** `BSVN-BIMGIS` (để trống) → chạy `BSVN-BIMGIS\Luu-MaNguon-Len-GitHub.bat`.

## Sau này dùng như cũ
- Sửa website → `Day-Website-Len-GitHub.bat`.
- Cập nhật mô hình BIMGIS → `Xuat-GitHubPages.bat` rồi `Day-Len-GitHub.bat`.
- Lưu mã nguồn BIMGIS → `Luu-MaNguon-Len-GitHub.bat`.

Token hết hạn → website ngừng cập nhật (web cũ vẫn chạy). Tạo token mới và thay secret `DEPLOY_TOKEN`.
