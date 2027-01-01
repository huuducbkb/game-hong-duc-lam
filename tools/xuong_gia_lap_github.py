"""Giả lập GitHub cho bài thử Playwright của Xưởng video.

Ba nhóm endpoint cần giả:
- `GET /repos/.../contents/<đường>.json` với `Accept: application/vnd.github.raw+json`
  → trả **nguyên văn** nội dung manifest (giống GitHub thật khi đọc `main`).
- Git Data API (`git/ref`, `git/commits`, `git/trees`, `git/blobs`, `git/refs`) → để
  xoá hàng loạt gộp 1 commit.
- Còn lại: trả `{"sha": "fake"}` như cũ.
"""
import json


def tra_manifest(route, du_lieu):
    """Trả manifest nếu URL là Contents API của 1 tệp JSON; None nếu không khớp."""
    if route.request.method != "GET":
        return None
    duong = route.request.url.split("/contents/")
    if len(duong) != 2:
        return None
    ten = duong[1].split("?")[0]
    if ten not in du_lieu:
        return None
    route.fulfill(status=200, content_type="application/json",
                  body=json.dumps(du_lieu[ten], ensure_ascii=False))
    return ten


def tra_thu_muc(route, du_lieu):
    """Trả danh sách tệp của 1 thư mục (`GET /contents/<thư mục>?ref=main`)."""
    if route.request.method != "GET":
        return None
    duong = route.request.url.split("/contents/")
    if len(duong) != 2:
        return None
    thu_muc = duong[1].split("?")[0]
    if thu_muc not in du_lieu:
        return None
    ds = [{"type": "file", "name": n, "path": thu_muc + "/" + n, "sha": "sha-" + n}
          for n in du_lieu[thu_muc]]
    route.fulfill(status=200, content_type="application/json", body=json.dumps(ds))
    return thu_muc


def tra_git(route, nhan=None):
    """Trả lời Git Data API; None nếu không khớp. `nhan` ghi lại các bước đã gọi."""
    p = route.request.url.split("api.github.com")[-1].split("?")[0]
    if p.endswith("/git/ref/heads/main"):
        route.fulfill(status=200, content_type="application/json",
                      body='{"object":{"type":"commit","sha":"base-sha"}}')
        buoc = "ref"
    elif p.endswith("/git/commits/base-sha"):
        route.fulfill(status=200, content_type="application/json",
                      body='{"sha":"base-sha","tree":{"sha":"base-tree"}}')
        buoc = "commit-goc"
    elif p.endswith("/git/blobs"):
        route.fulfill(status=201, content_type="application/json", body='{"sha":"blob-gia"}')
        buoc = "blob"
    elif p.endswith("/git/trees"):
        route.fulfill(status=201, content_type="application/json", body='{"sha":"tree-moi"}')
        buoc = "tree"
    elif p.endswith("/git/commits"):
        route.fulfill(status=201, content_type="application/json", body='{"sha":"commit-moi"}')
        buoc = "commit"
    elif p.endswith("/git/refs/heads/main"):
        route.fulfill(status=200, content_type="application/json",
                      body='{"object":{"type":"commit","sha":"commit-moi"}}')
        buoc = "cap-nhat-ref"
    else:
        return None
    if nhan is not None:
        nhan.append((buoc, route.request.method, route.request.post_data))
    return buoc
