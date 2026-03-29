import os
import sys
import json
import requests

# ── 配置 ──────────────────────────────────────────────────────────────────────
# 在清华云盘网页上，对目标文件夹创建"上传链接"，粘贴到这里
# 链接形如：https://cloud.tsinghua.edu.cn/u/d/xxxxxxxxxxxxxxxx/
UPLOAD_SHARE_LINK = ""

DEST_DIR   = "/"          # 云端目标目录
CHUNK_SIZE = 50 * 1024 * 1024   # 每块 50 MB，可按需调整

target_file = ""
# ─────────────────────────────────────────────────────────────────────────────

SERVER = "https://cloud.tsinghua.edu.cn"


def parse_share_token(share_link: str) -> str:
    token = share_link.rstrip("/").split("/")[-1]
    if not token:
        raise ValueError(f"无法从链接中解析 token：{share_link}")
    return token


def get_fileserver_upload_url(token: str) -> str:
    """通过上传分享链接获取 fileserver 真实上传地址"""
    api_url = f"{SERVER}/api/v2.1/upload-links/{token}/upload/?from=api"
    resp = requests.get(api_url, timeout=30)
    if resp.status_code != 200:
        raise RuntimeError(f"获取上传 URL 失败 [{resp.status_code}]：{resp.text}")
    data = resp.json()
    upload_url = data.get("upload_link") if isinstance(data, dict) else data
    if not isinstance(upload_url, str) or not upload_url.startswith("http"):
        raise RuntimeError(f"无法解析上传 URL，响应：{resp.text}")
    return upload_url


def upload_chunked(upload_url: str, local_path: str, dest_dir: str) -> None:
    file_name  = os.path.basename(local_path)
    file_size  = os.path.getsize(local_path)
    total_mb   = file_size / 1024 / 1024
    num_chunks = (file_size + CHUNK_SIZE - 1) // CHUNK_SIZE

    print(f"文件大小：{total_mb:.1f} MB，分 {num_chunks} 块（每块 {CHUNK_SIZE//1024//1024} MB）上传")

    with open(local_path, "rb") as fh:
        chunk_idx = 0
        offset = 0

        while offset < file_size:
            chunk_data  = fh.read(CHUNK_SIZE)
            chunk_end   = offset + len(chunk_data) - 1
            is_last     = (chunk_end == file_size - 1)

            headers = {
                "Content-Range":       f"bytes {offset}-{chunk_end}/{file_size}",
                "Content-Disposition": f'attachment; filename="{file_name}"',
            }

            resp = requests.post(
                f"{upload_url}?ret-json=1",
                headers=headers,
                data={"parent_dir": dest_dir, "replace": "1"},
                files={"file": (file_name, chunk_data, "application/octet-stream")},
                timeout=300,
            )

            chunk_idx += 1
            pct = (chunk_end + 1) / file_size * 100

            if resp.status_code == 200:
                if is_last:
                    print(f"\r[{pct:5.1f}%] 块 {chunk_idx}/{num_chunks} 上传完成")
                    try:
                        info = resp.json()
                        print(f"服务器响应：{json.dumps(info, ensure_ascii=False)}")
                    except Exception:
                        print(f"服务器响应：{resp.text}")
                else:
                    print(f"\r[{pct:5.1f}%] 块 {chunk_idx}/{num_chunks} 已上传…", end="", flush=True)
            else:
                print(f"\n上传失败于第 {chunk_idx} 块 [{resp.status_code}]：{resp.text}")
                sys.exit(1)

            offset += len(chunk_data)

    print(f"上传成功：{dest_dir.rstrip('/')}/{file_name}")


def main() -> None:
    if not UPLOAD_SHARE_LINK:
        print("请在脚本顶部填写 UPLOAD_SHARE_LINK（清华云盘上传链接）。")
        sys.exit(1)

    if not os.path.isfile(target_file):
        print(f"目标文件不存在：{target_file}")
        sys.exit(1)

    token = parse_share_token(UPLOAD_SHARE_LINK)
    print("正在获取 fileserver 上传地址 …")
    upload_url = get_fileserver_upload_url(token)
    print(f"上传地址：{upload_url}")

    upload_chunked(upload_url, target_file, DEST_DIR)


if __name__ == "__main__":
    main()
