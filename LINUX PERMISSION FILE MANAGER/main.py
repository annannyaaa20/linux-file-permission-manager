
import os
import json
import html
import stat
import time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

BASE_DIR = Path(__file__).resolve().parent
DEMO_DIR = BASE_DIR / "demo_files"
DEMO_DIR.mkdir(exist_ok=True)

SAMPLE_FILE = DEMO_DIR / "sample.txt"
if not SAMPLE_FILE.exists():
    SAMPLE_FILE.write_text("This is a sample file for testing Linux permissions.\n")

def get_file(filename):
    path = (DEMO_DIR / filename).resolve()
    if path.parent != DEMO_DIR.resolve() or not path.is_file():
        raise ValueError("Please select a valid file from the demo_files folder.")
    return path

def permission_details(path):
    mode = stat.S_IMODE(path.stat().st_mode)
    return mode, stat.filemode(path.stat().st_mode), format(mode, "03o")


def make_page(filename, message=""):
    path = get_file(filename)
    mode, symbolic, numeric = permission_details(path)
    file_info = path.stat()

    file_size = f"{file_info.st_size:,} bytes"

    file_type = path.suffix.lstrip(".").upper() + " file" if path.suffix else "Unknown"

    modified_time = time.strftime(
        "%d %b %Y, %I:%M %p",
        time.localtime(file_info.st_mtime)
    )


    files = sorted(p.name for p in DEMO_DIR.iterdir() if p.is_file())

    options = "".join(
        f'<option value="{html.escape(name)}" {"selected" if name == filename else ""}>{html.escape(name)}</option>'
        for name in files
    )

    def tick(bit):
        return "checked" if mode & bit else ""

    command = f"chmod {numeric} {path}"

    page = r"""<!DOCTYPE html>

       
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Linux Permission Manager</title>
<style>
:root {
    --navy: #17243b;
    --blue: #4968e8;
    --blue-light: #eef1ff;
    --ink: #202b40;
    --muted: #8791a5;
    --line: #e9edf4;
    --bg: #f5f7fb;
    --green: #159b70;
}
* { box-sizing: border-box; }
body {
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
.layout { display: flex; min-height: 100vh; }
.sidebar {
    width: 245px;
    background: var(--navy);
    color: white;
    padding: 30px 20px;
    display: flex;
    flex-direction: column;
}
.brand { display: flex; align-items: center; gap: 12px; margin-bottom: 55px; }
.brand-icon {
    width: 42px; height: 42px; border-radius: 13px;
    background: #4968e8; display: grid; place-items: center;
    font-size: 21px;
}
.brand strong { font-size: 15px; letter-spacing: .2px; }
.brand small { display: block; color: #aab5c9; margin-top: 4px; font-size: 11px; }
.nav-label { color: #8290a9; font-size: 10px; font-weight: 700; letter-spacing: 1.5px; margin: 0 12px 14px; }
.nav-item {
    padding: 13px 14px; border-radius: 10px; color: #c4cddd;
    font-size: 13px; margin-bottom: 7px;
}
.nav-item.active { background: #293b5d; color: white; }
.nav-item span { margin-right: 12px; }
.sidebar-bottom { margin-top: auto; color: #93a0b7; font-size: 11px; line-height: 1.7; padding: 12px; }
.main { flex: 1; min-width: 0; padding: 34px 5%; }
.topbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 34px; gap: 15px; }
.eyebrow { color: var(--blue); font-size: 11px; font-weight: 700; letter-spacing: 1.5px; text-transform: uppercase; }
h1 { font-size: 27px; margin: 8px 0 7px; letter-spacing: -.7px; }
.subtitle { color: var(--muted); font-size: 13px; margin: 0; }
.status-pill {
    background: #e8f7f1; color: #16845f; border-radius: 30px;
    padding: 9px 13px; font-size: 11px; font-weight: 700; white-space: nowrap;
}
.stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 22px; }
.card {
    background: white; border: 1px solid var(--line); border-radius: 15px;
    padding: 21px; box-shadow: 0 5px 20px rgba(28,43,73,.035);
}
.stat-label { color: var(--muted); font-size: 11px; font-weight: 600; }
.stat-value { font-size: 22px; font-weight: 750; margin-top: 10px; }
.stat-note { color: #9aa3b3; font-size: 10px; margin-top: 5px; }
.content-grid { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(250px, .85fr); gap: 18px; align-items: start; }
.section-title { font-size: 15px; font-weight: 750; margin: 0 0 6px; }
.section-sub { font-size: 11px; color: var(--muted); margin: 0 0 20px; }
.file-select {
    width: 100%; padding: 12px 13px; border: 1px solid var(--line);
    border-radius: 9px; background: #fbfcfe; color: var(--ink); font-size: 12px;
    margin-bottom: 19px;
}
.permission-table { width: 100%; border-collapse: collapse; }
.permission-table th {
    color: #9aa3b3; font-size: 10px; font-weight: 700;
    text-transform: uppercase; letter-spacing: .7px; padding: 10px 7px;
    border-bottom: 1px solid var(--line); text-align: center;
}
.permission-table th:first-child { text-align: left; }
.permission-table td { padding: 15px 7px; border-bottom: 1px solid #f0f2f6; text-align: center; }
.permission-table td:first-child { text-align: left; }
.role { font-size: 12px; font-weight: 700; }
.role small { display: block; color: var(--muted); font-size: 10px; font-weight: 400; margin-top: 4px; }
input[type="checkbox"] {
    width: 17px; height: 17px; accent-color: var(--blue); cursor: pointer;
}
.apply {
    border: 0; background: var(--blue); color: white; border-radius: 9px;
    padding: 13px 19px; font-weight: 700; font-size: 12px; cursor: pointer;
    margin-top: 20px; box-shadow: 0 5px 12px rgba(73,104,232,.2);
}
.apply:hover { background: #3856d5; }
.preview {
    background: #f7f8ff; border: 1px solid #e8ebff; border-radius: 12px;
    padding: 17px; margin-top: 20px;
}
.preview-label { color: #7c88a8; font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; }
.preview-number { font-size: 30px; font-weight: 800; color: var(--blue); margin: 6px 0; }
.preview-symbol { font-family: monospace; color: #66718a; font-size: 13px; }
.path { background: #f8f9fc; border: 1px solid var(--line); border-radius: 9px; padding: 12px; font-size: 10px; color: #69758b; overflow-wrap: anywhere; margin-top: 8px; }
.command { font-family: monospace; background: #17243b; color: #dce6ff; border-radius: 9px; padding: 14px; font-size: 10px; line-height: 1.7; overflow-wrap: anywhere; margin-top: 9px; }
.info-row { display: flex; justify-content: space-between; font-size: 11px; padding: 12px 0; border-bottom: 1px solid var(--line); gap: 10px; }
.info-row span:first-child { color: var(--muted); }
.info-row strong { text-align: right; }
.message { display: none; background: #e8f7f1; color: #137b59; border-radius: 9px; padding: 12px; font-size: 12px; margin-top: 14px; }
.message.error { background: #fff0ef; color: #b13e38; }
.footer { color: #a1a9b7; font-size: 10px; text-align: center; padding: 25px 0 5px; }
@media (max-width: 850px) {
    .sidebar { width: 190px; }
    .content-grid { grid-template-columns: 1fr; }
}
@media (max-width: 600px) {
    .sidebar { display: none; }
    .main { padding: 23px 15px; }
    .stats { grid-template-columns: 1fr; }
    h1 { font-size: 23px; }
}
</style>
</head>
<body>
<div class="layout">
    <aside class="sidebar">
        <div class="brand">
            <div class="brand-icon">🔐</div>
            <div><strong>Permission Manager</strong><small>LINUX FILE TOOLS</small></div>
        </div>
        <div class="nav-label">WORKSPACE</div>
        <div class="nav-item active"><span>▦</span>Permission Manager</div>
        <div class="nav-item"><span>▤</span>File Overview</div>
        <div class="sidebar-bottom">A simple tool to view and manage file permissions.<br><br>Project demonstration · Python</div>
    </aside>

    <main class="main">
        <div class="topbar">
            <div>
                <div class="eyebrow">FILE SECURITY / DASHBOARD</div>
                <h1>Linux File Permission Manager</h1>
                <p class="subtitle">View, understand and update file access permissions.</p>
            </div>
            <div class="status-pill">● LOCAL SERVER ACTIVE</div>
        </div>

        <div class="stats">
            <div class="card">
                <div class="stat-label">SELECTED FILE</div>
                <div class="stat-value" style="font-size:17px" id="selectedFile">__FILENAME__</div>
                <div class="stat-note">File in your demo folder</div>
            </div>
            <div class="card">
                <div class="stat-label">NUMERIC PERMISSION</div>
                <div class="stat-value" id="topNumeric">__NUMERIC__</div>
                <div class="stat-note">Current access mode</div>
            </div>
            <div class="card">
                <div class="stat-label">SYMBOLIC PERMISSION</div>
                <div class="stat-value" style="font-size:17px;font-family:monospace" id="topSymbolic">__SYMBOLIC__</div>
                <div class="stat-note">Read · Write · Execute</div>
            </div>
        </div>

        <div class="content-grid">
            <section class="card">
                <h2 class="section-title">Configure permissions</h2>
                <p class="section-sub">Choose what each user category is allowed to do.</p>

                <label class="stat-label" for="fileSelect">CHOOSE A FILE</label>
                <select class="file-select" id="fileSelect" onchange="changeFile()">__OPTIONS__</select>
                <div style="display:flex; gap:10px; flex-wrap:wrap; margin-bottom:18px;">
    <input type="file" id="filePicker" style="max-width:220px; font-size:11px;">
    <button class="apply" style="margin-top:0;" onclick="uploadSelectedFile()">
        + Add File
    </button>
</div>

                <table class="permission-table">
                    <thead><tr><th>User type</th><th>Read</th><th>Write</th><th>Execute</th></tr></thead>
                    <tbody>
                        <tr>
                            <td><div class="role">Owner<small>File creator / owner</small></div></td>
                            <td><input type="checkbox" id="owner_r" __OR__ onchange="updatePreview()"></td>
                            <td><input type="checkbox" id="owner_w" __OW__ onchange="updatePreview()"></td>
                            <td><input type="checkbox" id="owner_x" __OX__ onchange="updatePreview()"></td>
                        </tr>
                        <tr>
                            <td><div class="role">Group<small>Assigned user group</small></div></td>
                            <td><input type="checkbox" id="group_r" __GR__ onchange="updatePreview()"></td>
                            <td><input type="checkbox" id="group_w" __GW__ onchange="updatePreview()"></td>
                            <td><input type="checkbox" id="group_x" __GX__ onchange="updatePreview()"></td>
                        </tr>
                        <tr>
                            <td><div class="role">Others<small>All other users</small></div></td>
                            <td><input type="checkbox" id="others_r" __TR__ onchange="updatePreview()"></td>
                            <td><input type="checkbox" id="others_w" __TW__ onchange="updatePreview()"></td>
                            <td><input type="checkbox" id="others_x" __TX__ onchange="updatePreview()"></td>
                        </tr>
                    </tbody>
                </table>

                <div class="preview">
                    <div class="preview-label">Live permission preview</div>
                    <div class="preview-number" id="previewNumber">__NUMERIC__</div>
                    <div class="preview-symbol" id="previewSymbol">__SYMBOLIC__</div>
                    <div id="permissionExplanation" style="white-space:pre-line;font-size:11px;color:#59657c;line-height:1.7;margin-top:12px;"></div>
                </div>
                <button class="apply" onclick="applyPermissions()">Apply permissions ↗</button>
                <button class="apply" style="background:#e9edf8;color:#34415c;box-shadow:none;margin-top:10px;" onclick="resetPermissions()">Reset to 644</button>
                <div class="message" id="message"></div>
            </section>

            <aside>
                <section class="card">
                    <h2 class="section-title">File information</h2>
                    <p class="section-sub">Details of the selected file.</p>
                    <div class="info-row"><span>File name</span><strong id="infoName">__FILENAME__</strong></div>
                    <div class="info-row"><span>File type</span><strong>__FILETYPE__</strong></div>
                    <div class="info-row"><span>File size</span><strong>__FILESIZE__</strong></div>
                    <div class="info-row"><span>Last modified</span><strong>__MODIFIED__</strong></div>
                    <div class="info-row"><span>Permission</span><strong id="infoPermission">__NUMERIC__</strong></div>
                    <div class="info-row"><span>Access groups</span><strong>3 categories</strong></div>
                    <p class="stat-label" style="margin-top:20px">FILE LOCATION</p>
                    <div class="path">__PATH__</div>
                </section>
                <section class="card" style="margin-top:18px">
                    <h2 class="section-title">Terminal command</h2>
                    <p class="section-sub">Equivalent Linux chmod command.</p>
                    <div class="command" id="command">__COMMAND__</div>
                </section>
            </aside>
        </div>
        <div class="footer">Linux File Permission Manager · Built with Python</div>
    </main>
</div>

<script>
const filename = __FILENAME_JS__;
const bits = [
    ["owner_r", 256], ["owner_w", 128], ["owner_x", 64],
    ["group_r", 32], ["group_w", 16], ["group_x", 8],
    ["others_r", 4], ["others_w", 2], ["others_x", 1]
];

function getMode() {
    let mode = 0;
    bits.forEach(([id, value]) => {
        if (document.getElementById(id).checked) mode += value;
    });
    return mode;
}

function symbolic(mode) {
    let result = "";
    [[256,128,64],[32,16,8],[4,2,1]].forEach(group => {
        result += (mode & group[0] ? "r" : "-");
        result += (mode & group[1] ? "w" : "-");
        result += (mode & group[2] ? "x" : "-");
    });
    return "-" + result;
}

function updatePreview() {
    const mode = getMode();
    const number = mode.toString(8).padStart(3, "0");
    document.getElementById("previewNumber").textContent = number;
    document.getElementById("previewSymbol").textContent = symbolic(mode);
    explainPermissions(mode);
}

function changeFile() {
    window.location.href = "/?file=" + encodeURIComponent(document.getElementById("fileSelect").value);
}
async function uploadSelectedFile() {
    const file = document.getElementById("filePicker").files[0];

    if (!file) {
        alert("Please select a file first.");
        return;
    }

    try {
        const response = await fetch(
            "/upload?filename=" + encodeURIComponent(file.name),
            { method: "POST", body: file }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Upload failed.");
        }

        alert("File added successfully!");
        window.location.href = "/?file=" + encodeURIComponent(result.filename);

    } catch (error) {
        alert(error.message);
    }
}
function resetPermissions() {
    const defaults = {
        owner_r: true,
        owner_w: true,
        owner_x: false,
        group_r: true,
        group_w: false,
        group_x: false,
        others_r: true,
        others_w: false,
        others_x: false
    };

    Object.entries(defaults).forEach(([id, checked]) => {
        document.getElementById(id).checked = checked;
    });

    updatePreview();
    applyPermissions();
}
async function applyPermissions() {
    const message = document.getElementById("message");
    message.style.display = "block";
    message.className = "message";
    message.textContent = "Applying permissions...";

    try {
        const response = await fetch("/apply", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({filename: filename, mode: getMode()})
        });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || "Unable to apply permissions.");
        message.textContent = "✓ " + result.message;
        setTimeout(() => window.location.reload(), 900);
    } catch (error) {
        message.className = "message error";
        message.textContent = error.message;
    }
}

updatePreview();
</script>
</body>
</html>"""

    replacements = {
        "__FILETYPE__": html.escape(file_type),
        "__FILESIZE__": html.escape(file_size),
        "__MODIFIED__": html.escape(modified_time),
        "__FILENAME__": html.escape(filename),
        "__FILENAME_JS__": json.dumps(filename),
        "__NUMERIC__": numeric,
        "__SYMBOLIC__": symbolic,
        "__PATH__": html.escape(str(path)),
        "__COMMAND__": html.escape(command),
        "__OPTIONS__": options,
        "__OR__": tick(0o400), "__OW__": tick(0o200), "__OX__": tick(0o100),
        "__GR__": tick(0o040), "__GW__": tick(0o020), "__GX__": tick(0o010),
        "__TR__": tick(0o004), "__TW__": tick(0o002), "__TX__": tick(0o001),
    }
    for old, new in replacements.items():
        page = page.replace(old, new)
    return page

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = parse_qs(urlparse(self.path).query)
        filename = query.get("file", ["sample.txt"])[0]
        try:
            content = make_page(filename).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(content)
        except Exception as error:
            self.send_error(400, str(error))

    
    def do_POST(self):
        parsed = urlparse(self.path)

        if parsed.path == "/upload":
            try:
                query = parse_qs(parsed.query)
                filename = Path(query.get("filename", ["uploaded_file"])[0]).name

                if not filename:
                    raise ValueError("Invalid filename.")

                length = int(self.headers.get("Content-Length", 0))

                if length <= 0 or length > 10 * 1024 * 1024:
                    raise ValueError("File must be between 1 byte and 10 MB.")

                content = self.rfile.read(length)

                destination = DEMO_DIR / filename
                if destination.exists():
                    stem = destination.stem
                    suffix = destination.suffix
                    counter = 1
                    while destination.exists():
                        destination = DEMO_DIR / f"{stem}_{counter}{suffix}"
                        counter += 1

                destination.write_bytes(content)

                response = {"filename": destination.name}
                body = json.dumps(response).encode("utf-8")
                self.send_response(200)

            except Exception as error:
                body = json.dumps({"error": str(error)}).encode("utf-8")
                self.send_response(400)

        elif parsed.path == "/apply":
            try:
                length = int(self.headers.get("Content-Length", 0))
                data = json.loads(self.rfile.read(length).decode("utf-8"))
                path = get_file(data["filename"])
                mode = int(data["mode"])

                if mode < 0 or mode > 0o777:
                    raise ValueError("Invalid permission value.")

                os.chmod(path, mode)
                response = {"message": "Permissions updated successfully!"}
                body = json.dumps(response).encode("utf-8")
                self.send_response(200)

            except Exception as error:
                body = json.dumps({"error": str(error)}).encode("utf-8")
                self.send_response(400)

        else:
            self.send_error(404)
            return

        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


print("Linux File Permission Manager is running!")
print("Open http://127.0.0.1:8000 in your browser.")
server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\nServer stopped.")
    server.server_close()
