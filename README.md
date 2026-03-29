# Tsinghua Cloud Tools

## 中文说明

一个用于向清华云盘上传链接进行分块上传的小脚本，适合上传大文件。

### 功能
- 通过上传分享链接自动获取真实上传地址
- 按块上传文件（默认每块 50 MB）
- 显示上传进度与最终响应

### 依赖
- Python 3.8+
- `requests`

安装依赖：

```bash
pip install requests
```

### 使用方法
1. 编辑 `upload.py`，填写以下变量：
   - `UPLOAD_SHARE_LINK`：清华云盘中目标文件夹的“上传链接”
   - `target_file`：本地待上传文件路径
   - `DEST_DIR`：云端目标目录（默认 `/`）
   - `CHUNK_SIZE`：分块大小（默认 `50 * 1024 * 1024`）
2. 运行脚本：

```bash
python upload.py
```

### 注意事项
- 需要在清华云盘网页端先创建可上传的分享链接。
- 上传失败时可根据返回状态码与响应内容排查。

---

## English

A small script for chunked upload to Tsinghua Cloud (upload-link based), suitable for large files.

### Features
- Resolve the real fileserver upload URL from a share upload link
- Upload files in chunks (default: 50 MB each)
- Show progress and final server response

### Requirements
- Python 3.8+
- `requests`

Install dependency:

```bash
pip install requests
```

### Usage
1. Edit `upload.py` and set these variables:
   - `UPLOAD_SHARE_LINK`: upload link created for the target folder in Tsinghua Cloud
   - `target_file`: local file path to upload
   - `DEST_DIR`: destination directory on cloud (default `/`)
   - `CHUNK_SIZE`: chunk size (default `50 * 1024 * 1024`)
2. Run:

```bash
python upload.py
```

### Notes
- You must create an upload share link on the Tsinghua Cloud web page first.
- If upload fails, check HTTP status code and response message for troubleshooting.
