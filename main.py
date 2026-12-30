import socket, ssl, threading, time, re, os, random, string
from datetime import datetime
from urllib.request import Request, urlopen
from urllib.error import HTTPError
try:
    import yt_dlp
except:
    yt_dlp = None
from kivy.app import App
from kivy.lang import Builder
from kivy.clock import mainthread
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty, NumericProperty
from kivy.core.clipboard import Clipboard
from kivy.core.window import Window
Window.clearcolor = (0.035, 0.055, 0.09, 1)
DOWNLOAD_FOLDER = "/storage/emulated/0/Download"
HISTORY_FILE = "/storage/emulated/0/Download/scan_history.txt"
try:
    os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)
except:
    pass
class SilentLogger:
    def debug(self, msg): pass
    def info(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg): pass
KV = """
<RootUI>:
    orientation: "vertical"
    padding: "12dp"
    spacing: "8dp"
    canvas.before:
        Color:
            rgba: 0.035, 0.055, 0.09, 1
        Rectangle:
            pos: self.pos
            size: self.size
    Label:
        text: "MY TOOLKIT PRO"
        bold: True
        font_size: "22sp"
        color: 0.2, 0.9, 0.7, 1
        size_hint_y: None
        height: "45dp"
    ScreenManager:
        id: manager
        Screen:
            name: "downloader"
            BoxLayout:
                orientation: "vertical"
                spacing: "8dp"
                Label:
                    text: "VIDEO DOWNLOADER"
                    color: 0.2, 0.8, 1, 1
                    bold: True
                    size_hint_y: None
                    height: "30dp"
                TextInput:
                    id: url_input
                    hint_text: "Paste TikTok / YouTube link"
                    multiline: False
                    size_hint_y: None
                    height: "48dp"
                    background_color: 0.08, 0.12, 0.18, 1
                    foreground_color: 1, 1, 1, 1
                    hint_text_color: 0.5, 0.5, 0.5, 1
                    padding: "12dp"
                BoxLayout:
                    spacing: "8dp"
                    size_hint_y: None
                    height: "42dp"
                    Button:
                        text: "Paste Link"
                        background_color: 0.1, 0.4, 0.6, 1
                        on_release: root.paste_link()
                    Spinner:
                        id: quality
                        text: "720p"
                        values: ["Best", "720p", "360p"]
                        background_color: 0.2, 0.25, 0.33, 1
                BoxLayout:
                    spacing: "8dp"
                    size_hint_y: None
                    height: "55dp"
                    Button:
                        text: "Download MP4"
                        bold: True
                        background_color: 0.05, 0.65, 0.48, 1
                        on_release: root.start_download("video")
                    Button:
                        text: "Audio"
                        bold: True
                        background_color: 0.6, 0.2, 0.9, 1
                        on_release: root.start_download("audio")
                Button:
                    text: "Cancel Download"
                    background_color: 0.85, 0.2, 0.2, 1
                    size_hint_y: None
                    height: "42dp"
                    on_release: root.cancel_download()
                ProgressBar:
                    id: dl_progress
                    max: 100
                    value: 0
                    size_hint_y: None
                    height: "12dp"
                Label:
                    text: root.dl_text
                    color: 0.6, 0.8, 0.9, 1
                    size_hint_y: None
                    height: "70dp"
                    halign: "center"
                    text_size: self.size
                Label:
                    text: "Downloads save to Download folder"
                    color: 0.5, 0.6, 0.7, 1
        Screen:
            name: "scanner"
            BoxLayout:
                orientation: "vertical"
                spacing: "8dp"
                Label:
                    text: "WEBSITE SCANNER"
                    color: 0.2, 0.9, 0.7, 1
                    bold: True
                    size_hint_y: None
                    height: "30dp"
                TextInput:
                    id: target
                    text: "github.com"
                    multiline: False
                    size_hint_y: None
                    height: "48dp"
                    background_color: 0.08, 0.12, 0.18, 1
                    foreground_color: 1, 1, 1, 1
                    padding: "12dp"
                BoxLayout:
                    spacing: "8dp"
                    size_hint_y: None
                    height: "42dp"
                    Button:
                        text: "Google"
                        background_color: 0.2, 0.25, 0.33, 1
                        on_release: root.set_target("google.com")
                    Button:
                        text: "GitHub"
                        background_color: 0.2, 0.25, 0.33, 1
                        on_release: root.set_target("github.com")
                    Button:
                        text: "Paste"
                        background_color: 0.1, 0.4, 0.6, 1
                        on_release: root.paste_target()
                Button:
                    id: scan_btn
                    text: "START WEBSITE SCAN"
                    bold: True
                    background_color: 0.05, 0.65, 0.48, 1
                    size_hint_y: None
                    height: "55dp"
                    on_release: root.start_scan()
                BoxLayout:
                    spacing: "8dp"
                    size_hint_y: None
                    height: "42dp"
                    Button:
                        text: "Copy Results"
                        background_color: 0.1, 0.4, 0.6, 1
                        on_release: root.copy_results()
                    Button:
                        text: "History"
                        background_color: 0.2, 0.25, 0.33, 1
                        on_release: root.show_history()
                ProgressBar:
                    id: scan_progress
                    max: 100
                    value: 0
                    size_hint_y: None
                    height: "12dp"
                Label:
                    text: root.scan_text
                    color: 0.6, 0.8, 0.9, 1
                    size_hint_y: None
                    height: "25dp"
                ScrollView:
                    do_scroll_x: False
                    Label:
                        id: results
                        text: "Waiting for scan..."
                        color: 0.85, 0.9, 1, 1
                        size_hint_y: None
                        height: max(self.texture_size[1] + dp(40), dp(180))
                        text_size: self.width - dp(10), None
                        halign: "left"
                        valign: "top"
                        padding: "5dp", "10dp"
        Screen:
            name: "password"
            BoxLayout:
                orientation: "vertical"
                spacing: "10dp"
                Label:
                    text: "PASSWORD GENERATOR"
                    color: 0.9, 0.6, 1, 1
                    bold: True
                    size_hint_y: None
                    height: "30dp"
                TextInput:
                    id: password_output
                    text: "Tap Generate"
                    multiline: False
                    readonly: True
                    size_hint_y: None
                    height: "55dp"
                    font_size: "18sp"
                    halign: "center"
                    background_color: 0.08, 0.12, 0.18, 1
                    foreground_color: 0.2, 0.9, 0.7, 1
                    padding: "12dp"
                Label:
                    text: root.pass_strength
                    color: 0.6, 0.8, 0.9, 1
                    size_hint_y: None
                    height: "30dp"
                Label:
                    text: "Length: " + str(int(length_slider.value))
                    color: 1, 1, 1, 1
                    size_hint_y: None
                    height: "30dp"
                Slider:
                    id: length_slider
                    min: 6
                    max: 32
                    value: 16
                    step: 1
                    size_hint_y: None
                    height: "40dp"
                BoxLayout:
                    size_hint_y: None
                    height: "45dp"
                    Label:
                        text: "Numbers"
                        color: 1, 1, 1, 1
                    CheckBox:
                        id: use_numbers
                        active: True
                    Label:
                        text: "Symbols"
                        color: 1, 1, 1, 1
                    CheckBox:
                        id: use_symbols
                        active: True
                Button:
                    text: "GENERATE PASSWORD"
                    bold: True
                    background_color: 0.6, 0.2, 0.9, 1
                    size_hint_y: None
                    height: "55dp"
                    on_release: root.generate_password()
                Button:
                    text: "Copy Password"
                    background_color: 0.1, 0.4, 0.6, 1
                    size_hint_y: None
                    height: "48dp"
                    on_release: root.copy_password()
                Label:
                    text: "Longer + symbols = stronger"
                    color: 0.5, 0.6, 0.7, 1
    BoxLayout:
        spacing: "8dp"
        size_hint_y: None
        height: "55dp"
        Button:
            text: "Downloader"
            bold: True
            background_color: 0.1, 0.5, 0.8, 1
            on_release: root.switch_screen("downloader")
        Button:
            text: "Scanner"
            bold: True
            background_color: 0.05, 0.65, 0.48, 1
            on_release: root.switch_screen("scanner")
        Button:
            text: "Password"
            bold: True
            background_color: 0.6, 0.2, 0.9, 1
            on_release: root.switch_screen("password")
"""
class RootUI(BoxLayout):
    dl_text = StringProperty("Ready")
    scan_text = StringProperty("Ready")
    pass_strength = StringProperty("Strength: -")
    cancelled = False
    def switch_screen(self, name):
        self.ids.manager.current = name
    def generate_password(self):
        length = int(self.ids.length_slider.value)
        chars = string.ascii_letters
        if self.ids.use_numbers.active:
            chars += string.digits
        if self.ids.use_symbols.active:
            chars += "!@#$%^&*_-+="
        password = "".join(random.choice(chars) for i in range(length))
        self.ids.password_output.text = password
        if length >= 16 and self.ids.use_symbols.active:
            self.pass_strength = "Strength: VERY STRONG"
        elif length >= 12:
            self.pass_strength = "Strength: Strong"
        elif length >= 8:
            self.pass_strength = "Strength: Medium"
        else:
            self.pass_strength = "Strength: Weak"
    def copy_password(self):
        Clipboard.copy(self.ids.password_output.text)
        self.pass_strength = "Copied! Paste it anywhere"
    def paste_link(self):
        self.ids.url_input.text = Clipboard.paste().strip()
    def cancel_download(self):
        self.cancelled = True
        self.dl_text = "Cancelling..."
    @mainthread
    def dl_update(self, value, text):
        self.ids.dl_progress.value = value
        self.dl_text = text
    def progress_hook(self, d):
        if self.cancelled:
            raise Exception("Cancelled")
        if d["status"] == "downloading":
            downloaded = d.get("downloaded_bytes", 0)
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            speed = d.get("speed") or 0
            eta = d.get("eta") or 0
            percent = downloaded * 100 / total if total > 0 else 0
            text = str(round(percent,1)) + "% " + str(round(downloaded/1024/1024,1)) + "MB/" + str(round(total/1024/1024,1)) + "MB " + str(round(speed/1024/1024,1)) + "MB/s " + str(eta) + "s"
            self.dl_update(percent, text)
        elif d["status"] == "finished":
            self.dl_update(100, "100% Finishing...")
    def start_download(self, mode):
        if yt_dlp is None:
            self.dl_text = "yt-dlp not installed"
            return
        match = re.search(r"https?://\S+", self.ids.url_input.text.strip())
        if not match:
            self.dl_text = "Paste a link first"
            return
        self.cancelled = False
        self.ids.dl_progress.value = 0
        self.dl_text = "Downloading..."
        threading.Thread(target=self.download, args=(match.group(0), mode), daemon=True).start()
    def download(self, url, mode):
        try:
            if mode == "audio":
                fmt = "bestaudio/best"
            else:
                q = self.ids.quality.text
                fmt = "18/best[height<=360]/best" if q == "360p" else "22/18/best"
            options = {"outtmpl": DOWNLOAD_FOLDER + "/%(title)s.%(ext)s", "format": fmt, "quiet": True, "no_warnings": True, "noprogress": True, "logger": SilentLogger(), "progress_hooks": [self.progress_hook], "extractor_args": {"youtube": {"player_client": ["android","ios","tv","web"]}}}
            with yt_dlp.YoutubeDL(options) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
            self.dl_update(100, "Done! Saved to:\n" + filename)
        except Exception as e:
            self.dl_update(0, "Cancelled" if self.cancelled else "Error: " + str(e)[:100])
    def set_target(self, text):
        self.ids.target.text = text
    def paste_target(self):
        self.ids.target.text = Clipboard.paste().strip()
    def copy_results(self):
        Clipboard.copy(self.ids.results.text)
        self.scan_text = "Copied!"
    def show_history(self):
        try:
            f = open(HISTORY_FILE, "r"); text = f.read(); f.close()
            self.ids.results.text = text if text else "No history yet"
        except:
            self.ids.results.text = "No history yet"
    def save_history(self, domain, ip, status):
        try:
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            f = open(HISTORY_FILE, "a"); f.write(now + "  " + domain + "  " + ip + "  " + status + "\n"); f.close()
        except:
            pass
    def clean_domain(self, text):
        text = text.strip().lower()
        text = re.sub(r"^https?://", "", text)
        return text.split("/")[0].split("?")[0].split(":")[0]
    def start_scan(self):
        domain = self.clean_domain(self.ids.target.text)
        if not domain or "." not in domain:
            self.ids.results.text = "INVALID WEBSITE"
            return
        self.ids.target.text = domain
        self.ids.scan_progress.value = 0
        self.scan_text = "Starting scan..."
        self.ids.results.text = "SCANNING " + domain + "..."
        self.ids.scan_btn.disabled = True
        threading.Thread(target=self.scan_website, args=(domain,), daemon=True).start()
    @mainthread
    def scan_update(self, value, text):
        self.ids.scan_progress.value = value
        self.scan_text = text
    @mainthread
    def scan_finish(self, output):
        self.ids.results.text = output
        self.ids.scan_progress.value = 100
        self.scan_text = "Scan finished"
        self.ids.scan_btn.disabled = False
    def scan_website(self, domain):
        lines = ["SCAN COMPLETE", "------------------------", "", "Website: " + domain]
        self.scan_update(20, "Finding IP...")
        try:
            ip = socket.gethostbyname(domain)
            lines.append("IP Address: " + ip)
        except:
            lines.append("Status: DOWN")
            self.scan_finish("\n".join(lines)); return
        self.scan_update(50, "Checking HTTPS...")
        headers = {}; status_text = "DOWN"; start = time.time()
        try:
            req = Request("https://" + domain, headers={"User-Agent": "Mozilla/5.0"})
            resp = urlopen(req, timeout=10)
            elapsed = int((time.time() - start) * 1000)
            headers = resp.headers; status_text = "UP " + str(resp.status)
            lines += ["", "Status: UP", "HTTP Code: " + str(resp.status), "Response Time: " + str(elapsed) + " ms", "Server: " + str(headers.get("Server", "Hidden"))]
            resp.close()
        except HTTPError as e:
            headers = e.headers or {}; status_text = "UP " + str(e.code)
            lines += ["", "HTTP Code: " + str(e.code)]
        except Exception as e:
            lines += ["", "Status: DOWN", "Error: " + str(e)[:100]]
        checks = [("Strict-Transport-Security","HSTS"),("Content-Security-Policy","CSP"),("X-Frame-Options","X-Frame"),("X-Content-Type-Options","X-Content-Type"),("Referrer-Policy","Referrer Policy"),("Permissions-Policy","Permissions Policy")]
        lines += ["", "SECURITY HEADERS"]; score = 0
        for name, label in checks:
            try: found = bool(headers.get(name))
            except: found = False
            if found: score += 1; lines.append("[YES] " + label)
            else: lines.append("[NO]  " + label)
        lines.append("Security Score: " + str(score) + "/6")
        self.scan_update(85, "Checking SSL...")
        try:
            ctx = ssl.create_default_context()
            sock = socket.create_connection((domain, 443), timeout=8)
            ssock = ctx.wrap_socket(sock, server_hostname=domain)
            cert = ssock.getpeercert()
            lines += ["", "SSL: Valid", "SSL Expires: " + str(cert.get("notAfter", "Unknown"))]
            ssock.close()
        except:
            lines += ["", "SSL: Not valid"]
        lines += ["", "TIME: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
        self.save_history(domain, ip, status_text)
        self.scan_finish("\n".join(lines))
class ToolkitApp(App):
    def build(self):
        Builder.load_string(KV)
        self.title = "MY TOOLKIT PRO"
        return RootUI()
if __name__ == "__main__":
    ToolkitApp().run()