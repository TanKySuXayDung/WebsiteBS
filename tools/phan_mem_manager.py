"""Local admin tool for BSVN-WEBSITE: manage Software tab items + images + YouTube + Git push."""

import base64
import http.server
import json
import mimetypes
import os
import re
import shutil
import socketserver
import subprocess
import sys
import time
import unicodedata
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT_DIR / "data" / "phan-mem.js"
IMAGES_ROOT = ROOT_DIR / "assets" / "images" / "phan-mem"
PORT = 8090

HEADER_COMMENT = """/* =====================================================================
   DỮ LIỆU: PHẦN MỀM  (hiển thị ở trang phan-mem.html và trang chủ)
   ---------------------------------------------------------------------
   Thêm tự động bằng file Them-Phan-Mem.bat hoặc sửa trực tiếp tại đây.

   id       : mã định danh duy nhất (tự tạo theo tên)
   tieuDe   : tên phần mềm
   anh      : ảnh đại diện (đặt trong assets/images/)
   anhLogo  : true nếu ảnh là logo (hiển thị nguyên, không cắt)
   danhMuc  : "Phần mềm BIM" | "Phần mềm thiết kế" | "Phần mềm dự toán"
              | "Phần mềm quản lý" | "Plugin & Add-in"
   nhan     : "Tự phát triển" | "Phân phối" | "Hãng – tư vấn & đào tạo"
   mauNhan  : "do" | "xanh" | "xam"
   moTa     : mô tả ngắn 1–2 câu
   gioiThieu: bài giới thiệu chi tiết (nhiều đoạn xuống dòng)
   youtube  : link video YouTube giới thiệu
   hinhAnh  : mảng các ảnh minh họa bổ sung ["assets/images/..."]
   tinhNang : mảng các tính năng nổi bật ["Tính năng 1", ...]
   the      : mảng từ khóa ngắn ["Revit", "Civil 3D"]
   link     : trang HTML chi tiết riêng (bỏ trống sẽ dùng chi-tiet.html?id=...)
   nut      : các nút bấm [{ text, href }]
   noiBat   : true → hiện ở trang chủ
   ===================================================================== */

"""

BADGE_COLOR_MAP = {
    "Tự phát triển": "do",
    "Phân phối": "xanh",
    "Hãng – tư vấn & đào tạo": "xam",
}


def _find_exe(candidates: List[str]) -> Optional[str]:
    for c in candidates:
        found = shutil.which(c)
        if found:
            return found
        if Path(c).is_file():
            return c
    return None


def _slugify_vi(text: str) -> str:
    s = text.strip().replace("đ", "d").replace("Đ", "d")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", s.lower()).strip("-_")
    return slug or f"phan-mem-{int(time.time())}"


def _read_software_list() -> List[Dict[str, Any]]:
    if not DATA_FILE.exists():
        return []
    node_exe = _find_exe(
        [
            "node",
            r"C:\Program Files\nodejs\node.exe",
            r"C:\Program Files (x86)\nodejs\node.exe",
        ]
    )
    if node_exe:
        js = (
            "globalThis.window = { DATA: {} };"
            f"require({json.dumps(str(DATA_FILE))});"
            "console.log(JSON.stringify(window.DATA.phanMem || []));"
        )
        proc = subprocess.run(
            [node_exe, "-e", js],
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=str(ROOT_DIR),
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return json.loads(proc.stdout.strip())

    # Fallback: parse if file was stored as clean JSON array
    raw = DATA_FILE.read_text(encoding="utf-8")
    idx = raw.find("[")
    end = raw.rfind("]")
    if idx != -1 and end > idx:
        return json.loads(raw[idx : end + 1])
    return []


def _write_software_list(items: List[Dict[str, Any]]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    body = "window.DATA.phanMem = " + json.dumps(items, ensure_ascii=False, indent=2) + ";\n"
    DATA_FILE.write_text(HEADER_COMMENT + body, encoding="utf-8")


def _save_data_url_image(folder: Path, prefix: str, filename: str, data_url: str) -> str:
    folder.mkdir(parents=True, exist_ok=True)
    if "," not in data_url:
        raise ValueError("Dữ liệu ảnh không hợp lệ.")
    header, b64 = data_url.split(",", 1)
    ext = Path(filename).suffix.lower()
    if ext not in {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}:
        if "png" in header:
            ext = ".png"
        elif "webp" in header:
            ext = ".webp"
        else:
            ext = ".jpg"
    out_name = f"{prefix}-{int(time.time() * 1000)}{ext}"
    out_path = folder / out_name
    out_path.write_bytes(base64.b64decode(b64))
    return out_path.relative_to(ROOT_DIR).as_posix()


def _git_exe() -> Optional[str]:
    return _find_exe(
        [
            "git",
            r"C:\Users\Admin\AppData\Local\Programs\Git\cmd\git.exe",
            r"C:\Program Files\Git\cmd\git.exe",
            r"C:\Program Files (x86)\Git\cmd\git.exe",
        ]
    )


def _run_git(args: List[str], stream_cli: bool = False) -> Tuple[int, str]:
    git = _git_exe()
    if not git:
        return 1, "Không tìm thấy git.exe trên máy."
    if stream_cli:
        proc = subprocess.run([git, *args], cwd=str(ROOT_DIR))
        return proc.returncode, ""
    proc = subprocess.run(
        [git, *args],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    out = "\n".join(x for x in [proc.stdout.strip(), proc.stderr.strip()] if x)
    return proc.returncode, out


def _ensure_git_identity() -> None:
    _, name_out = _run_git(["config", "user.name"])
    if not name_out.strip():
        _run_git(["config", "user.name", "TanKySuXayDung"])
    _, mail_out = _run_git(["config", "user.email"])
    if not mail_out.strip():
        _run_git(["config", "user.email", "TanKySuXayDung@users.noreply.github.com"])


def _git_push_changes(commit_msg: str, stream_cli: bool = False) -> Dict[str, Any]:
    logs: List[str] = []

    def step(msg: str) -> None:
        if stream_cli:
            print(msg, flush=True)
        else:
            logs.append(msg)

    _ensure_git_identity()
    step("[1/4] Dang dong goi cac file thay doi...")
    code, out = _run_git(["add", "-A"], stream_cli=stream_cli)
    if out:
        logs.append(out)
    if code != 0:
        return {"ok": False, "log": "\n".join(logs) or "Lỗi git add."}

    _, status_out = _run_git(["status", "--porcelain"])
    if status_out.strip():
        step("[2/4] Dang luu ban ghi (git commit)...")
        code, c_out = _run_git(["commit", "-m", commit_msg], stream_cli=stream_cli)
        if c_out:
            logs.append(c_out)
        if code != 0:
            return {"ok": False, "log": "\n".join(logs) or "Không thể git commit."}
    else:
        step("[2/4] Khong co thay doi moi can commit, kiem tra dong bo...")

    step("[3/4] Dang dong bo voi GitHub (origin/main)...")
    f_code, f_out = _run_git(["fetch", "origin"], stream_cli=stream_cli)
    if f_out:
        logs.append(f_out)
    if f_code == 0:
        anc_code, _ = _run_git(["merge-base", "--is-ancestor", "origin/main", "HEAD"])
        if anc_code != 0:
            m_code, m_out = _run_git(
                ["merge", "--no-edit", "-X", "ours", "--allow-unrelated-histories", "origin/main"],
                stream_cli=stream_cli,
            )
            if m_out:
                logs.append(m_out)
            if m_code != 0:
                _run_git(["merge", "--abort"])
                return {
                    "ok": False,
                    "log": "\n".join(logs)
                    + "\n\n[Lỗi]: Có xung đột khi gộp với GitHub. Hãy kiểm tra lại thay đổi trên nhánh main.",
                }

    step("[4/4] Dang day len GitHub (git push origin main)...")
    code, p_out = _run_git(["push", "--progress", "origin", "main"], stream_cli=stream_cli)
    if p_out:
        logs.append(p_out)
    if code == 0:
        return {"ok": True, "log": "\n".join(logs) or "Đã đẩy toàn bộ Website lên GitHub thành công!"}
    return {
        "ok": False,
        "log": "\n".join(logs)
        + "\n\n[Gợi ý]: Nếu GitHub yêu cầu đăng nhập lần đầu, hãy đăng nhập trong cửa sổ bật lên hoặc GitHub Desktop rồi bấm lại.",
    }


ADMIN_HTML = r"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Quản lý Tab Phần mềm · BIMTechVN</title>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; font-family: "Segoe UI", Arial, sans-serif; background: #0f172a; color: #e2e8f0; }
    header {
      background: #1e293b; border-bottom: 1px solid #334155; padding: 14px 24px;
      display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    }
    header h1 { margin: 0; font-size: 18px; color: #f8fafc; }
    header p { margin: 2px 0 0; font-size: 12.5px; color: #94a3b8; }
    .head-actions { display: flex; gap: 10px; flex-wrap: wrap; }
    .wrap { max-width: 1220px; margin: 20px auto; padding: 0 18px; display: grid; grid-template-columns: 1.25fr 0.95fr; gap: 20px; }
    @media (max-width: 960px) { .wrap { grid-template-columns: 1fr; } }
    .panel { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 20px; }
    .panel h2 { margin: 0 0 14px; font-size: 16px; color: #f8fafc; display: flex; justify-content: space-between; align-items: center; }
    .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
    @media (max-width: 640px) { .grid2 { grid-template-columns: 1fr; } }
    label { display: flex; flex-direction: column; gap: 5px; font-size: 13px; color: #cbd5e1; margin-bottom: 12px; }
    input[type="text"], input[type="url"], select, textarea {
      width: 100%; padding: 9px 11px; border-radius: 8px; border: 1px solid #475569;
      background: #0f172a; color: #f8fafc; font-size: 13.5px; font-family: inherit;
    }
    textarea { resize: vertical; line-height: 1.5; }
    .check-inline { flex-direction: row; align-items: center; gap: 8px; cursor: pointer; }
    .btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 6px;
      padding: 9px 15px; border-radius: 8px; border: 1px solid transparent;
      font-size: 13.5px; font-weight: 600; cursor: pointer; text-decoration: none;
    }
    .btn-primary { background: #2563eb; color: #fff; }
    .btn-primary:hover { background: #1d4ed8; }
    .btn-success { background: #16a34a; color: #fff; }
    .btn-success:hover { background: #15803d; }
    .btn-ghost { background: #0f172a; color: #e2e8f0; border-color: #475569; }
    .btn-ghost:hover { border-color: #94a3b8; }
    .btn-danger { background: #dc2626; color: #fff; padding: 5px 10px; font-size: 12px; }
    .btn-mini { padding: 5px 10px; font-size: 12px; }
    .actions-bar { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 8px; }
    .status-box {
      margin-top: 14px; padding: 11px 14px; border-radius: 8px; font-size: 13px;
      background: #0f172a; border: 1px solid #334155; white-space: pre-wrap; display: none;
    }
    .status-box.ok { border-color: #16a34a; color: #86efac; display: block; }
    .status-box.err { border-color: #dc2626; color: #fca5a5; display: block; }
    .yt-preview { margin-top: 8px; border-radius: 8px; overflow: hidden; border: 1px solid #334155; aspect-ratio: 16/9; display: none; }
    .yt-preview iframe { width: 100%; height: 100%; border: 0; }
    .thumb-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 6px; }
    .thumb-wrap { position: relative; width: 76px; height: 58px; border-radius: 6px; overflow: hidden; border: 1px solid #475569; }
    .thumb-wrap img { width: 100%; height: 100%; object-fit: cover; }
    .thumb-del {
      position: absolute; top: 2px; right: 2px; width: 18px; height: 18px; border-radius: 99px;
      border: 0; background: rgba(220,38,38,0.9); color: #fff; font-size: 11px; cursor: pointer;
    }
    .sw-list { display: flex; flex-direction: column; gap: 10px; max-height: 78vh; overflow-y: auto; }
    .sw-row {
      display: flex; gap: 12px; align-items: center; padding: 10px; border-radius: 9px;
      background: #0f172a; border: 1px solid #334155;
    }
    .sw-row img { width: 64px; height: 48px; object-fit: cover; border-radius: 6px; background: #1e293b; flex-shrink: 0; }
    .sw-row-info { flex: 1; min-width: 0; }
    .sw-row-info strong { display: block; font-size: 14px; color: #f8fafc; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .sw-row-info span { font-size: 12px; color: #94a3b8; }
    .sw-row-btns { display: flex; gap: 6px; flex-shrink: 0; }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Quản lý Tab Phần mềm — Website BIMTechVN</h1>
      <p>Thêm phần mềm kèm ảnh, link YouTube, giới thiệu chi tiết -> Lưu tự động và đẩy thẳng lên GitHub</p>
    </div>
    <div class="head-actions">
      <a class="btn btn-ghost" href="/site/phan-mem.html" target="_blank">Xem trước Tab Phần mềm</a>
      <button class="btn btn-primary" type="button" onclick="resetForm()">+ Thêm phần mềm mới</button>
    </div>
  </header>

  <main class="wrap">
    <section class="panel">
      <h2 id="form-heading">Thêm phần mềm mới</h2>
      <form id="sw-form">
        <input type="hidden" id="edit-id" value="" />
        <label>
          Tên phần mềm *
          <input type="text" id="tieuDe" required placeholder="VD: BSVN BIM-GIS Viewer Pro" />
        </label>

        <div class="grid2">
          <label>
            Danh mục
            <select id="danhMuc">
              <option>Plugin &amp; Add-in</option>
              <option>Phần mềm BIM</option>
              <option>Phần mềm thiết kế</option>
              <option>Phần mềm dự toán</option>
              <option>Phần mềm quản lý</option>
            </select>
          </label>
          <label>
            Nhãn loại
            <select id="nhan">
              <option>Tự phát triển</option>
              <option>Phân phối</option>
              <option>Hãng – tư vấn &amp; đào tạo</option>
            </select>
          </label>
        </div>

        <div class="grid2">
          <label>
            Nhà phát triển
            <input type="text" id="nhaPhatTrien" value="BIMTECH" />
          </label>
          <label>
            Phiên bản (tùy chọn)
            <input type="text" id="phienBan" placeholder="VD: v2.0" />
          </label>
        </div>

        <label>
          Từ khóa (cách nhau bằng dấu phẩy)
          <input type="text" id="the" placeholder="VD: Civil 3D, Revit, Hạ tầng" />
        </label>

        <label>
          Link Video YouTube (dán mọi dạng link youtube.com hoặc youtu.be)
          <input type="url" id="youtube" placeholder="https://www.youtube.com/watch?v=..." oninput="updateYtPreview()" />
          <div id="yt-preview" class="yt-preview"></div>
        </label>

        <div class="grid2">
          <label>
            Ảnh đại diện (từ máy tính)
            <input type="file" id="coverFile" accept="image/*" />
            <div id="cover-preview" class="thumb-row"></div>
          </label>
          <label>
            Thêm nhiều ảnh minh họa (tùy chọn)
            <input type="file" id="galleryFiles" accept="image/*" multiple />
            <div id="gallery-preview" class="thumb-row"></div>
          </label>
        </div>

        <label>
          Mô tả ngắn (hiện ở khung ngoài danh sách) *
          <textarea id="moTa" rows="2" required placeholder="1-2 câu tóm tắt công dụng của phần mềm..."></textarea>
        </label>

        <label>
          Bài giới thiệu chi tiết (hiện đầy đủ khi bấm vào xem phần mềm)
          <textarea id="gioiThieu" rows="5" placeholder="Viết giới thiệu chi tiết, xuống dòng thành từng đoạn rõ ràng..."></textarea>
        </label>

        <label>
          Tính năng nổi bật (mỗi dòng 1 ý, tùy chọn)
          <textarea id="tinhNang" rows="3" placeholder="Tự động chuyển đổi tọa độ VN-2000&#10;Hiển thị 3D trên nền bản đồ vệ tinh"></textarea>
        </label>

        <label class="check-inline">
          <input type="checkbox" id="noiBat" checked />
          <span>Hiển thị nổi bật ngoài Trang chủ</span>
        </label>

        <div class="actions-bar">
          <button type="button" class="btn btn-primary" onclick="submitSoftware(false)">
            1. Lưu vào Website (Xem thử)
          </button>
          <button type="button" class="btn btn-success" onclick="submitSoftware(true)">
            2. Lưu &amp; Tự động Đẩy lên GitHub
          </button>
        </div>
        <div id="status-box" class="status-box"></div>
      </form>
    </section>

    <section class="panel">
      <h2>
        <span>Danh sách phần mềm (<span id="sw-count">0</span>)</span>
        <button type="button" class="btn btn-success btn-mini" onclick="pushOnly()">Đẩy toàn bộ Web lên GitHub</button>
      </h2>
      <div id="sw-list" class="sw-list"></div>
    </section>
  </main>

  <script>
    let allItems = [];
    let currentCoverPath = "";
    let currentGallery = [];
    let pendingCoverData = null;
    let pendingGalleryData = [];

    function extractYtId(raw) {
      const s = String(raw || "").trim();
      if (!s) return "";
      if (/^[a-zA-Z0-9_-]{11}$/.test(s)) return s;
      const m = s.match(/(?:v=|youtu\.be\/|embed\/|shorts\/|live\/)([a-zA-Z0-9_-]{11})/);
      return m ? m[1] : "";
    }

    function updateYtPreview() {
      const box = document.getElementById("yt-preview");
      const id = extractYtId(document.getElementById("youtube").value);
      if (!id) {
        box.style.display = "none";
        box.innerHTML = "";
        return;
      }
      box.style.display = "block";
      box.innerHTML = `<iframe src="https://www.youtube.com/embed/${id}?rel=0" allowfullscreen></iframe>`;
    }

    function readFileAsDataUrl(file) {
      return new Promise((resolve, reject) => {
        const r = new FileReader();
        r.onload = () => resolve({ name: file.name, dataUrl: r.result });
        r.onerror = reject;
        r.readAsDataURL(file);
      });
    }

    document.getElementById("coverFile").addEventListener("change", async (e) => {
      const f = e.target.files[0];
      if (!f) return;
      pendingCoverData = await readFileAsDataUrl(f);
      renderThumbs();
    });

    document.getElementById("galleryFiles").addEventListener("change", async (e) => {
      const files = Array.from(e.target.files || []);
      for (const f of files) {
        pendingGalleryData.push(await readFileAsDataUrl(f));
      }
      renderThumbs();
    });

    function renderThumbs() {
      const cBox = document.getElementById("cover-preview");
      const coverSrc = pendingCoverData ? pendingCoverData.dataUrl : (currentCoverPath ? `/site/${currentCoverPath}` : "");
      cBox.innerHTML = coverSrc ? `<div class="thumb-wrap"><img src="${coverSrc}"></div>` : "";

      const gBox = document.getElementById("gallery-preview");
      let html = "";
      currentGallery.forEach((p, idx) => {
        html += `<div class="thumb-wrap"><img src="/site/${p}"><button type="button" class="thumb-del" onclick="removeExistingGallery(${idx})">x</button></div>`;
      });
      pendingGalleryData.forEach((obj, idx) => {
        html += `<div class="thumb-wrap"><img src="${obj.dataUrl}"><button type="button" class="thumb-del" onclick="removePendingGallery(${idx})">x</button></div>`;
      });
      gBox.innerHTML = html;
    }

    function removeExistingGallery(idx) {
      currentGallery.splice(idx, 1);
      renderThumbs();
    }

    function removePendingGallery(idx) {
      pendingGalleryData.splice(idx, 1);
      renderThumbs();
    }

    function showStatus(msg, ok) {
      const box = document.getElementById("status-box");
      box.className = "status-box " + (ok ? "ok" : "err");
      box.textContent = msg;
    }

    async function loadList() {
      const res = await fetch("/api/software");
      const data = await res.json();
      allItems = data.items || [];
      document.getElementById("sw-count").textContent = allItems.length;
      const list = document.getElementById("sw-list");
      list.innerHTML = allItems.map((it) => {
        const href = it.link ? `/site/${it.link}` : `/site/phan-mem/chi-tiet.html?id=${encodeURIComponent(it.id || "")}`;
        const thumb = it.anh ? `/site/${it.anh}` : "/site/assets/images/BS-Logo.png";
        return `
          <div class="sw-row">
            <img src="${thumb}" alt="" />
            <div class="sw-row-info">
              <strong title="${it.tieuDe}">${it.tieuDe}</strong>
              <span>${it.danhMuc || ""} ${it.youtube ? "· Có YouTube" : ""}</span>
            </div>
            <div class="sw-row-btns">
              <a class="btn btn-ghost btn-mini" href="${href}" target="_blank">Xem</a>
              <button type="button" class="btn btn-primary btn-mini" onclick="editItem('${it.id || ""}')">Sửa</button>
              <button type="button" class="btn btn-danger" onclick="deleteItem('${it.id || ""}', '${(it.tieuDe || "").replace(/'/g, "")}')">Xóa</button>
            </div>
          </div>`;
      }).join("");
    }

    function resetForm() {
      document.getElementById("sw-form").reset();
      document.getElementById("edit-id").value = "";
      document.getElementById("form-heading").textContent = "Thêm phần mềm mới";
      document.getElementById("nhaPhatTrien").value = "BIMTECH";
      document.getElementById("noiBat").checked = true;
      currentCoverPath = "";
      currentGallery = [];
      pendingCoverData = null;
      pendingGalleryData = [];
      renderThumbs();
      updateYtPreview();
    }

    function editItem(id) {
      const it = allItems.find((x) => x.id === id);
      if (!it) return;
      document.getElementById("edit-id").value = it.id || "";
      document.getElementById("form-heading").textContent = "Đang sửa: " + it.tieuDe;
      document.getElementById("tieuDe").value = it.tieuDe || "";
      document.getElementById("danhMuc").value = it.danhMuc || "Plugin & Add-in";
      document.getElementById("nhan").value = it.nhan || "Tự phát triển";
      document.getElementById("nhaPhatTrien").value = it.nhaPhatTrien || "BIMTECH";
      document.getElementById("phienBan").value = it.phienBan || "";
      document.getElementById("the").value = (it.the || []).join(", ");
      document.getElementById("youtube").value = it.youtube || "";
      document.getElementById("moTa").value = it.moTa || "";
      document.getElementById("gioiThieu").value = it.gioiThieu || "";
      document.getElementById("tinhNang").value = (it.tinhNang || []).join("\n");
      document.getElementById("noiBat").checked = Boolean(it.noiBat);
      currentCoverPath = it.anh || "";
      currentGallery = Array.isArray(it.hinhAnh) ? it.hinhAnh.slice() : [];
      pendingCoverData = null;
      pendingGalleryData = [];
      renderThumbs();
      updateYtPreview();
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    async function deleteItem(id, name) {
      if (!confirm(`Xóa phần mềm "${name}" khỏi website?`)) return;
      const res = await fetch("/api/software/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id }),
      });
      const data = await res.json();
      showStatus(data.message || "Đã xóa.", res.ok);
      if ((document.getElementById("edit-id").value || "") === id) resetForm();
      await loadList();
    }

    async function submitSoftware(pushToGithub) {
      const tieuDe = document.getElementById("tieuDe").value.trim();
      const moTa = document.getElementById("moTa").value.trim();
      if (!tieuDe || !moTa) {
        showStatus("Vui lòng nhập Tên phần mềm và Mô tả ngắn.", false);
        return;
      }
      showStatus(pushToGithub ? "Đang lưu và đẩy lên GitHub..." : "Đang lưu vào Website...", true);

      const payload = {
        editId: document.getElementById("edit-id").value.trim(),
        tieuDe,
        danhMuc: document.getElementById("danhMuc").value,
        nhan: document.getElementById("nhan").value,
        nhaPhatTrien: document.getElementById("nhaPhatTrien").value.trim() || "BIMTECH",
        phienBan: document.getElementById("phienBan").value.trim(),
        the: document.getElementById("the").value.split(",").map((s) => s.trim()).filter(Boolean),
        youtube: document.getElementById("youtube").value.trim(),
        moTa,
        gioiThieu: document.getElementById("gioiThieu").value.trim(),
        tinhNang: document.getElementById("tinhNang").value.split("\n").map((s) => s.trim()).filter(Boolean),
        noiBat: document.getElementById("noiBat").checked,
        existingCover: currentCoverPath,
        existingGallery: currentGallery,
        coverImage: pendingCoverData,
        galleryImages: pendingGalleryData,
        pushToGithub,
      };

      const res = await fetch("/api/software/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (res.ok && data.ok) {
        showStatus(data.message, true);
        if (data.item) editItem(data.item.id);
        await loadList();
      } else {
        showStatus(data.message || "Có lỗi xảy ra.", false);
      }
    }

    async function pushOnly() {
      showStatus("Đang đồng bộ và đẩy toàn bộ thay đổi lên GitHub...", true);
      const res = await fetch("/api/git-push", { method: "POST" });
      const data = await res.json();
      showStatus(data.log || data.message || "", Boolean(data.ok));
    }

    loadList();
  </script>
</body>
</html>
"""


class ManagerHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        pass

    def _send_json(self, status: int, data: Dict[str, Any]) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/":
            raw = ADMIN_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        if path == "/api/software":
            try:
                items = _read_software_list()
                self._send_json(200, {"ok": True, "items": items})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/site" or path.startswith("/site/"):
            rel = urllib.parse.unquote(path[len("/site") :].lstrip("/")) or "index.html"
            target = (ROOT_DIR / rel).resolve()
            if not str(target).startswith(str(ROOT_DIR.resolve())) or not target.exists():
                self.send_error(404)
                return
            if target.is_dir():
                target = target / "index.html"
                if not target.exists():
                    self.send_error(404)
                    return
            ctype, _ = mimetypes.guess_type(str(target))
            data = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ctype or "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        self.send_error(404)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/software/save":
            try:
                payload = self._read_json()
                items = _read_software_list()
                edit_id = str(payload.get("editId") or "").strip()
                tieu_de = str(payload.get("tieuDe") or "").strip()
                if not tieu_de:
                    self._send_json(400, {"ok": False, "message": "Thiếu tên phần mềm."})
                    return

                existing_ids = {str(x.get("id") or "") for x in items}
                if edit_id and edit_id in existing_ids:
                    item_id = edit_id
                else:
                    base_id = _slugify_vi(tieu_de)
                    item_id = base_id
                    n = 2
                    while item_id in existing_ids:
                        item_id = f"{base_id}-{n}"
                        n += 1

                img_folder = IMAGES_ROOT / item_id
                cover_path = str(payload.get("existingCover") or "").strip()
                if payload.get("coverImage"):
                    ci = payload["coverImage"]
                    cover_path = _save_data_url_image(img_folder, "cover", ci["name"], ci["dataUrl"])

                gallery: List[str] = [str(x) for x in (payload.get("existingGallery") or []) if x]
                for idx, gi in enumerate(payload.get("galleryImages") or []):
                    saved_rel = _save_data_url_image(img_folder, f"img-{idx + 1}", gi["name"], gi["dataUrl"])
                    gallery.append(saved_rel)

                nhan = str(payload.get("nhan") or "Tự phát triển").strip()
                existing_item = next((x for x in items if x.get("id") == item_id), None)

                new_item: Dict[str, Any] = {
                    "id": item_id,
                    "tieuDe": tieu_de,
                    "anh": cover_path or "assets/images/BS-Logo.png",
                    "danhMuc": str(payload.get("danhMuc") or "Plugin & Add-in").strip(),
                    "nhan": nhan,
                    "mauNhan": BADGE_COLOR_MAP.get(nhan, "xanh"),
                    "nhaPhatTrien": str(payload.get("nhaPhatTrien") or "BIMTECH").strip(),
                    "moTa": str(payload.get("moTa") or "").strip(),
                    "the": [str(t).strip() for t in (payload.get("the") or []) if str(t).strip()],
                    "noiBat": bool(payload.get("noiBat")),
                }
                if payload.get("phienBan"):
                    new_item["phienBan"] = str(payload["phienBan"]).strip()
                if payload.get("gioiThieu"):
                    new_item["gioiThieu"] = str(payload["gioiThieu"]).strip()
                if payload.get("youtube"):
                    new_item["youtube"] = str(payload["youtube"]).strip()
                if gallery:
                    new_item["hinhAnh"] = gallery
                tinh_nang = [str(x).strip() for x in (payload.get("tinhNang") or []) if str(x).strip()]
                if tinh_nang:
                    new_item["tinhNang"] = tinh_nang

                if existing_item:
                    if existing_item.get("anhLogo"):
                        new_item["anhLogo"] = True
                    if existing_item.get("link"):
                        new_item["link"] = existing_item["link"]
                    if existing_item.get("nut"):
                        new_item["nut"] = existing_item["nut"]
                    idx_pos = items.index(existing_item)
                    items[idx_pos] = new_item
                else:
                    items.insert(0, new_item)

                _write_software_list(items)
                msg = f"Đã lưu '{tieu_de}' vào data/phan-mem.js! Xem thử tại /site/phan-mem/chi-tiet.html?id={item_id}"

                if payload.get("pushToGithub"):
                    push_res = _git_push_changes(f"Cap nhat phan mem: {tieu_de}")
                    self._send_json(
                        200,
                        {
                            "ok": push_res["ok"],
                            "item": new_item,
                            "message": msg + "\n\n--- KẾT QUẢ GITHUB ---\n" + push_res["log"],
                        },
                    )
                    return

                self._send_json(200, {"ok": True, "item": new_item, "message": msg})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": f"Lỗi: {exc}"})
            return

        if path == "/api/software/delete":
            try:
                payload = self._read_json()
                del_id = str(payload.get("id") or "").strip()
                items = _read_software_list()
                remaining = [x for x in items if str(x.get("id") or "") != del_id]
                _write_software_list(remaining)
                img_dir = IMAGES_ROOT / del_id
                if img_dir.is_dir():
                    shutil.rmtree(img_dir, ignore_errors=True)
                self._send_json(200, {"ok": True, "message": f"Đã xóa phần mềm '{del_id}'."})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/git-push":
            res = _git_push_changes("Cap nhat tab Phan mem website BIMTechVN")
            self._send_json(200 if res["ok"] else 500, res)
            return

        self.send_error(404)


class ReusableServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main() -> None:
    if "--push" in sys.argv:
        res = _git_push_changes("Cap nhat website BIMTechVN", stream_cli=True)
        if res.get("log"):
            print(res["log"])
        sys.exit(0 if res.get("ok") else 1)

    server = ReusableServer(("127.0.0.1", PORT), ManagerHandler)
    print(f"Quan ly Tab Phan Mem dang chay tai http://127.0.0.1:{PORT}/")
    server.serve_forever()


if __name__ == "__main__":
    main()
