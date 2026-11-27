"""Render Windows-Terminal-style snapshots of the expected outputs as PNG.

Each snapshot is built as HTML (Windows Terminal chrome, WSL Ubuntu tab,
Campbell color scheme, Cascadia Mono) and screenshotted with headless Chrome,
then cropped to the window.

Usage:  python make_terminals.py
"""
import html
import pathlib
import subprocess
import tempfile

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
REPORT = HERE.parent
IMG = REPORT / "img"
FONTS = REPORT / "fonts"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

USER, HOST, CWD = "amir", "ASUS", "~/os-lab/hw3"
TITLE = f"{USER}@{HOST}: {CWD}"

# Campbell scheme (Windows Terminal default)
FG = "#CCCCCC"
BG = "#0C0C0C"
GREEN = "#16C60C"   # bright green: bold user@host in Ubuntu's PS1
BLUE = "#3B78FF"    # bright blue: bold path in Ubuntu's PS1
RED = "#E74856"     # bright red: grep --color match


def prompt(cmd=None):
    """An Ubuntu bash prompt line, optionally followed by a typed command."""
    s = (f'<span style="color:{GREEN}">{USER}@{HOST}</span>:'
         f'<span style="color:{BLUE}">{CWD}</span>$ ')
    if cmd is not None:
        s += html.escape(cmd)
    return s


def text(line):
    """Plain output line. {Z} marks a grep match that grep colors red."""
    out = html.escape(line)
    return out.replace("{Z}", f'<span style="color:{RED}">Z</span>')


CURSOR = '<span class="cursor"></span>'


LOG = [
    "2026-11-27 21:30:01 INFO  server started on port 8080",
    "2026-11-27 21:30:05 error disk /dev/sdb not found",
    "2026-11-27 21:31:12 INFO  user amir logged in",
    "2026-11-27 21:32:40 WARN  memory usage above 80%",
    "2026-11-27 21:33:15 error connection to database timed out",
    "2026-11-27 21:34:02 INFO  GET /api/users 200",
    "2026-11-27 21:35:33 ERROR permission denied: /etc/shadow",
    "2026-11-27 21:36:10 error failed to write cache file",
    "2026-11-27 21:37:00 INFO  server shutting down",
]
ERRORS = [l for l in LOG if "error" in l]
TIMES = [f"Fri Nov 27 21:40:{2 * i:02d} 2026" for i in range(1, 11)]

SNAPSHOTS = {
    "square": [[
        prompt("gcc -Wall -g ex1_square.c -o square"),
        prompt("./square"),
        text("Enter an integer: 12"),
        text("Child: received 12, sending 144"),
        text("Parent: 12^2 = 144"),
        prompt("./square"),
        text("Enter an integer: -7"),
        text("Child: received -7, sending 49"),
        text("Parent: -7^2 = 49"),
        prompt() + CURSOR,
    ]],
    "grep_wc": [[
        prompt("gcc -Wall -g ex2_grep_wc.c -o grep_wc"),
        prompt("cat log.txt"),
        *[text(l) for l in LOG],
        prompt('grep "error" < log.txt | wc -l'),
        text("3"),
        prompt("./grep_wc"),
        text("3"),
        prompt() + CURSOR,
    ]],
    "fifo": [
        [  # top pane: Terminal 2
            prompt("./sender"),
            text("sender: waiting for receiver..."),
            *[text(f"sender: sent message {i}") for i in range(1, 11)],
            prompt(),
        ],
        [  # bottom pane (focused): Terminal 1
            prompt("gcc -Wall -g sender.c -o sender"),
            prompt("gcc -Wall -g receiver.c -o receiver"),
            prompt("./receiver"),
            text("receiver: waiting for sender..."),
            *[text(f"receiver: message {i}: {t}") for i, t in enumerate(TIMES, 1)],
            text("receiver: EOF, sender closed the FIFO."),
            prompt("ls -l mydata"),
            text("ls: cannot access 'mydata': No such file or directory"),
            prompt() + CURSOR,
        ],
    ],
    "minishell_pipe": [[
        prompt("gcc -Wall -g ex4_minishell.c -o minishell"),
        prompt("./minishell"),
        text("mysh> ls -l | wc -l"),
        text("12"),
        text("mysh> ls | wc -l"),
        text("11"),
        text("mysh> cat log.txt | grep error"),
        *[text(l) for l in ERRORS],
        text("mysh> ls -l |"),
        text("mysh: syntax error near '|'"),
        text("mysh> exit"),
        prompt() + CURSOR,
    ]],
}

UBUNTU_ICON = """<svg width="16" height="16" viewBox="0 0 16 16">
<circle cx="8" cy="8" r="8" fill="#E95420"/>
<circle cx="8" cy="8" r="3.6" fill="none" stroke="#fff" stroke-width="1.5"/>
<circle cx="3.4" cy="8" r="1.4" fill="#fff"/>
<circle cx="10.3" cy="4" r="1.4" fill="#fff"/>
<circle cx="10.3" cy="12" r="1.4" fill="#fff"/>
</svg>"""

CSS = f"""
@font-face {{ font-family: "Cascadia Mono"; src: url("{(FONTS / 'CascadiaMono-Regular.ttf').as_uri()}"); }}
html, body {{ margin: 0; background: transparent; }}
body {{ padding: 28px; display: inline-block; }}
.win {{ width: 900px; background: {BG}; border: 1px solid #3a3a3a; border-radius: 8px;
        overflow: hidden; box-shadow: 0 10px 28px rgba(0,0,0,.40), 0 2px 6px rgba(0,0,0,.25); }}
.titlebar {{ height: 40px; background: #202020; display: flex; align-items: flex-end;
             font-family: "Segoe UI Variable Text", "Segoe UI", sans-serif; }}
.icon {{ font-family: "Segoe Fluent Icons", "Segoe MDL2 Assets"; }}
.tab {{ height: 33px; margin-left: 8px; width: 236px; box-sizing: border-box;
        background: {BG}; border-radius: 8px 8px 0 0; display: flex; align-items: center;
        gap: 9px; padding: 0 8px 0 12px; color: #fff; font-size: 12px; }}
.tab .title {{ flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.tab .x {{ font-size: 9px; color: #d0d0d0; width: 20px; text-align: center; }}
.btn {{ height: 33px; width: 34px; display: flex; align-items: center; justify-content: center;
        color: #d0d0d0; font-size: 12px; }}
.spacer {{ flex: 1; }}
.ctrl {{ align-self: stretch; width: 46px; display: flex; align-items: center;
         justify-content: center; color: #fff; font-size: 10px; }}
.body {{ padding: 0; }}
.pane {{ padding: 6px 10px 10px; font: 15px/1.32 "Cascadia Mono", Consolas, monospace;
         color: {FG}; white-space: pre; min-height: 20px; border: 1px solid transparent; }}
.split .pane {{ border-color: #2a2a2a; }}
.split .pane.focused {{ border-color: #0078D4; }}
.cursor {{ display: inline-block; width: 2px; height: 1.15em; background: #FFFFFF;
           vertical-align: -0.2em; }}
"""


def build_html(panes):
    split = len(panes) > 1
    pane_html = []
    for i, lines in enumerate(panes):
        focused = " focused" if (split and i == len(panes) - 1) else ""
        pane_html.append(f'<div class="pane{focused}">' + "\n".join(lines) + "</div>")
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head>
<body><div class="win">
  <div class="body{' split' if split else ''}">{''.join(pane_html)}</div>
</div></body></html>"""


def screenshot(page: pathlib.Path, out: pathlib.Path, scale=2):
    subprocess.run([
        CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--allow-file-access-from-files", f"--force-device-scale-factor={scale}",
        "--default-background-color=00000000", "--window-size=1000,1100",
        f"--screenshot={out}", page.as_uri(),
    ], check=True, capture_output=True)
    img = Image.open(out)
    bbox = img.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    img.crop(bbox).save(out)
    return img.crop(bbox).size


def main():
    IMG.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name, panes in SNAPSHOTS.items():
            page = pathlib.Path(tmp) / f"{name}.html"
            page.write_text(build_html(panes), encoding="utf-8")
            out = IMG / f"term_{name}.png"
            print(out.name, screenshot(page, out))


if __name__ == "__main__":
    main()
