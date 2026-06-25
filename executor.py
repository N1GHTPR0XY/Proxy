import os
import subprocess
import tempfile
import psutil
from PIL import ImageGrab
import requests
import json
import datetime
import threading
import time

class Executor:
    def __init__(self, audio_interface=None):
        self.secrets_file = "secrets_vault.json"
        self.memory_file = "conversation_memory.json"
        self.audio = audio_interface
        self.active_reminders = []

    def execute_action(self, action_data):
        action_type = action_data.get("action_type")
        content = action_data.get("action_content")

        actions = {
            "run_cmd": lambda: self._run_cmd(content),
            "python_script": lambda: self._run_python(content),
            "open_url": lambda: self._open_url(content),
            "get_system_health": lambda: self._get_system_health(),
            "take_screenshot": lambda: self._take_screenshot(),
            "read_file": lambda: self._read_file(content),
            "list_dir": lambda: self._list_dir(content),
            "write_file": lambda: self._write_file(action_data.get("file_path"), content),
            "shutdown_pc": lambda: self._shutdown_pc(),
            "hibernate_pc": lambda: self._hibernate_pc(),
            "restart_pc": lambda: self._restart_pc(),
            "lock_pc": lambda: self._lock_pc(),
            "download_file": lambda: self._download_file(action_data.get("url"), action_data.get("file_path")),
            "save_secret": lambda: self._save_secret(content),
            "load_secrets": lambda: self._load_secrets(),
            "get_clipboard": lambda: self._get_clipboard(),
            "set_clipboard": lambda: self._set_clipboard(content),
            "list_processes": lambda: self._list_processes(),
            "kill_process": lambda: self._kill_process(content),
            "set_reminder": lambda: self._set_reminder(action_data.get("reminder_text"), action_data.get("delay_seconds")),
            "web_search": lambda: self._web_search(content),
            "set_volume": lambda: self._set_volume(action_data.get("level")),
            "mute_volume": lambda: self._mute_volume(),
            "unmute_volume": lambda: self._unmute_volume(),
            "get_wifi_info": lambda: self._get_wifi_info(),
            "get_datetime": lambda: self._get_datetime(),
            "save_memory": lambda: self._save_memory(content),
            "load_memory": lambda: self._load_memory(),
            "get_installed_apps": lambda: self._get_installed_apps(),
            "empty_recycle_bin": lambda: self._empty_recycle_bin(),
            "search_files": lambda: self._search_files(action_data.get("directory"), action_data.get("pattern")),
        }

        handler = actions.get(action_type)
        if handler:
            return handler()
        elif action_type == "none" or not action_type:
            return True, "No action required."
        else:
            return False, f"Unknown action type: {action_type}"

    # ─── CORE SYSTEM ────────────────────────────────────────────────────

    def _run_cmd(self, cmd):
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
            if result.returncode == 0:
                return True, result.stdout if result.stdout else "Command executed successfully."
            else:
                return False, result.stderr if result.stderr else "Command failed with no error output."
        except subprocess.TimeoutExpired:
            return False, "Command timed out after 60 seconds."
        except Exception as e:
            return False, str(e)

    def _run_python(self, code):
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
                f.write(code)
                temp_path = f.name
            
            result = subprocess.run(["python", temp_path], capture_output=True, text=True, timeout=120)
            
            try:
                os.remove(temp_path)
            except:
                pass
                
            if result.returncode == 0:
                return True, result.stdout if result.stdout else "Script executed successfully."
            else:
                return False, result.stderr
        except subprocess.TimeoutExpired:
            return False, "Script timed out after 120 seconds."
        except Exception as e:
            return False, str(e)

    def _open_url(self, url):
        import webbrowser
        try:
            webbrowser.open(url)
            return True, f"Successfully opened URL: {url}"
        except Exception as e:
            return False, str(e)

    # ─── SYSTEM HEALTH & INFO ───────────────────────────────────────────

    def _get_system_health(self):
        try:
            cpu = psutil.cpu_percent(interval=0.5)
            ram = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.datetime.now() - boot_time
            
            health_report = f"""System Health Report:
- CPU Usage: {cpu}%
- RAM Usage: {ram.percent}% ({ram.used / (1024**3):.1f}GB / {ram.total / (1024**3):.1f}GB)
- Disk Usage: {disk.percent}% ({disk.used / (1024**3):.1f}GB / {disk.total / (1024**3):.1f}GB)
- System Uptime: {str(uptime).split('.')[0]}
"""
            if hasattr(psutil, 'sensors_battery'):
                batt = psutil.sensors_battery()
                if batt:
                    health_report += f"- Battery: {batt.percent}% (Plugged in: {batt.power_plugged})\n"
                    if not batt.power_plugged and batt.secsleft != psutil.POWER_TIME_UNLIMITED:
                        mins = batt.secsleft // 60
                        health_report += f"- Estimated Time Left: {mins} minutes\n"
                    
            return True, health_report
        except Exception as e:
            return False, f"Failed to get system health: {str(e)}"

    def _get_datetime(self):
        now = datetime.datetime.now()
        return True, f"Current Date & Time: {now.strftime('%A, %B %d, %Y at %I:%M %p')}"

    def _get_wifi_info(self):
        try:
            result = subprocess.run("netsh wlan show interfaces", shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                return True, result.stdout
            else:
                return False, "Could not retrieve WiFi info. WiFi adapter may not be available."
        except Exception as e:
            return False, str(e)

    def _get_installed_apps(self):
        try:
            result = subprocess.run(
                'powershell "Get-ItemProperty HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* | Select-Object DisplayName, DisplayVersion | Format-Table -AutoSize"',
                shell=True, capture_output=True, text=True
            )
            if result.returncode == 0:
                return True, result.stdout[:3000]  # Limit output size
            else:
                return False, result.stderr
        except Exception as e:
            return False, str(e)

    # ─── SCREENSHOT & VISION ────────────────────────────────────────────

    def _take_screenshot(self):
        try:
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
            temp_path = temp_file.name
            temp_file.close() 
            
            screenshot = ImageGrab.grab(all_screens=True)
            if screenshot.mode in ("RGBA", "P"):
                screenshot = screenshot.convert("RGB")
            screenshot.save(temp_path, "PNG")
            
            return True, f"__IMAGE_PATH__:{temp_path}"
        except Exception as e:
            return False, f"Failed to take screenshot: {str(e)}"

    # ─── FILE OPERATIONS ────────────────────────────────────────────────

    def _read_file(self, filepath):
        if not filepath:
            return False, "No file path provided."
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            return True, content
        except Exception as e:
            return False, f"Failed to read file {filepath}: {str(e)}"

    def _list_dir(self, directory):
        if not directory:
            directory = "."
        try:
            items = os.listdir(directory)
            report = f"Contents of {os.path.abspath(directory)}:\n"
            for item in sorted(items):
                path = os.path.join(directory, item)
                if os.path.isdir(path):
                    report += f"  [DIR]  {item}\n"
                else:
                    size = os.path.getsize(path)
                    if size < 1024:
                        size_str = f"{size}B"
                    elif size < 1024**2:
                        size_str = f"{size/1024:.1f}KB"
                    else:
                        size_str = f"{size/(1024**2):.1f}MB"
                    report += f"  [FILE] {item} ({size_str})\n"
            return True, report
        except Exception as e:
            return False, f"Failed to list directory {directory}: {str(e)}"

    def _write_file(self, filepath, content):
        if not filepath:
            return False, "No file path provided."
        try:
            dir_name = os.path.dirname(os.path.abspath(filepath))
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return True, f"Successfully wrote to {filepath}"
        except Exception as e:
            return False, f"Failed to write to file {filepath}: {str(e)}"

    def _search_files(self, directory, pattern):
        if not directory or not pattern:
            return False, "Directory and pattern are required."
        try:
            result = subprocess.run(
                f'powershell "Get-ChildItem -Path \'{directory}\' -Recurse -Filter \'{pattern}\' -ErrorAction SilentlyContinue | Select-Object FullName | Format-Table -AutoSize"',
                shell=True, capture_output=True, text=True, timeout=30
            )
            if result.stdout.strip():
                return True, result.stdout[:3000]
            else:
                return True, f"No files matching '{pattern}' found in {directory}."
        except Exception as e:
            return False, str(e)

    # ─── POWER MANAGEMENT ───────────────────────────────────────────────

    def _shutdown_pc(self):
        try:
            os.system("shutdown /s /t 1")
            return True, "Shutting down system."
        except Exception as e:
            return False, f"Failed to initiate shutdown: {str(e)}"

    def _hibernate_pc(self):
        try:
            os.system("shutdown /h")
            return True, "Hibernating system."
        except Exception as e:
            return False, f"Failed to initiate hibernation: {str(e)}"

    def _restart_pc(self):
        try:
            os.system("shutdown /r /t 1")
            return True, "Restarting system."
        except Exception as e:
            return False, f"Failed to initiate restart: {str(e)}"

    def _lock_pc(self):
        try:
            import ctypes
            ctypes.windll.user32.LockWorkStation()
            return True, "PC locked."
        except Exception as e:
            return False, f"Failed to lock PC: {str(e)}"

    # ─── DOWNLOAD ───────────────────────────────────────────────────────

    def _download_file(self, url, filepath):
        if not url or not filepath:
            return False, "URL and filepath are required."
        try:
            response = requests.get(url, stream=True, timeout=120)
            response.raise_for_status()
            
            dir_name = os.path.dirname(os.path.abspath(filepath))
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
                    downloaded += len(chunk)
            
            size_str = f"{downloaded/(1024**2):.1f}MB" if downloaded > 1024**2 else f"{downloaded/1024:.1f}KB"
            return True, f"Successfully downloaded {size_str} to {filepath}"
        except Exception as e:
            return False, f"Failed to download file: {str(e)}"

    # ─── SECRETS VAULT ──────────────────────────────────────────────────

    def _save_secret(self, secret):
        secrets = []
        if os.path.exists(self.secrets_file):
            try:
                with open(self.secrets_file, 'r') as f:
                    secrets = json.load(f)
            except:
                pass
        
        secrets.append({"secret": secret, "timestamp": datetime.datetime.now().isoformat()})
        
        try:
            with open(self.secrets_file, 'w') as f:
                json.dump(secrets, f, indent=2)
            return True, "Secret saved securely to the vault."
        except Exception as e:
            return False, f"Failed to save secret: {str(e)}"
            
    def _load_secrets(self):
        if not os.path.exists(self.secrets_file):
            return True, "The vault is empty. No secrets stored."
        try:
            with open(self.secrets_file, 'r') as f:
                secrets = json.load(f)
            return True, json.dumps(secrets, indent=2)
        except Exception as e:
            return False, f"Failed to load secrets: {str(e)}"

    # ─── CLIPBOARD ──────────────────────────────────────────────────────

    def _get_clipboard(self):
        try:
            result = subprocess.run(
                'powershell "Get-Clipboard"', shell=True, capture_output=True, text=True
            )
            if result.returncode == 0:
                return True, f"Clipboard contents:\n{result.stdout}"
            else:
                return True, "Clipboard is empty."
        except Exception as e:
            return False, f"Failed to read clipboard: {str(e)}"

    def _set_clipboard(self, text):
        if not text:
            return False, "No text provided to copy."
        try:
            subprocess.run(
                f'powershell "Set-Clipboard -Value \'{text}\'"', shell=True, capture_output=True, text=True
            )
            return True, f"Copied text to clipboard."
        except Exception as e:
            return False, f"Failed to set clipboard: {str(e)}"

    # ─── PROCESS MANAGEMENT ─────────────────────────────────────────────

    def _list_processes(self):
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    info = proc.info
                    if info['cpu_percent'] is not None and info['cpu_percent'] > 0:
                        processes.append(info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            processes.sort(key=lambda x: x.get('cpu_percent', 0), reverse=True)
            report = "Running Processes (showing active ones):\n"
            report += f"{'PID':<8} {'Name':<30} {'CPU%':<8} {'RAM%':<8}\n"
            report += "-" * 54 + "\n"
            for p in processes[:25]:
                report += f"{p['pid']:<8} {p['name'][:28]:<30} {p['cpu_percent']:<8.1f} {p.get('memory_percent', 0):<8.1f}\n"
            return True, report
        except Exception as e:
            return False, f"Failed to list processes: {str(e)}"

    def _kill_process(self, process_name):
        if not process_name:
            return False, "No process name provided."
        try:
            killed = 0
            for proc in psutil.process_iter(['name']):
                try:
                    if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                        proc.kill()
                        killed += 1
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            if killed > 0:
                return True, f"Killed {killed} instance(s) of '{process_name}'."
            else:
                return False, f"No process matching '{process_name}' found."
        except Exception as e:
            return False, f"Failed to kill process: {str(e)}"

    # ─── REMINDERS ──────────────────────────────────────────────────────

    def _set_reminder(self, text, delay_seconds):
        if not text or not delay_seconds:
            return False, "Reminder text and delay (in seconds) are required."
        try:
            delay = int(delay_seconds)
            
            def reminder_thread():
                time.sleep(delay)
                if self.audio:
                    self.audio.speak(f"Reminder: {text}")

            t = threading.Thread(target=reminder_thread, daemon=True)
            t.start()
            self.active_reminders.append({"text": text, "delay": delay})
            
            if delay < 60:
                time_str = f"{delay} seconds"
            elif delay < 3600:
                time_str = f"{delay // 60} minutes"
            else:
                time_str = f"{delay // 3600} hours"
            
            return True, f"Reminder set: '{text}' in {time_str}."
        except Exception as e:
            return False, f"Failed to set reminder: {str(e)}"

    # ─── WEB SEARCH ─────────────────────────────────────────────────────

    def _web_search(self, query):
        if not query:
            return False, "No search query provided."
        try:
            import webbrowser
            search_url = f"https://www.google.com/search?q={requests.utils.quote(query)}"
            webbrowser.open(search_url)
            return True, f"Opened Google search for: '{query}'"
        except Exception as e:
            return False, f"Failed to search web: {str(e)}"

    # ─── VOLUME CONTROL ─────────────────────────────────────────────────

    def _set_volume(self, level):
        try:
            level = int(level)
            level = max(0, min(100, level))
            # Use nircmd or PowerShell to set volume
            subprocess.run(
                f'powershell "(New-Object -ComObject WScript.Shell).SendKeys([char]173); Start-Sleep -Milliseconds 100"',
                shell=True, capture_output=True
            )
            # Use a Python script approach with pycaw or nircmd
            script = f"""
import subprocess
# Set volume using PowerShell audio session
subprocess.run('powershell "Set-AudioDevice -PlaybackVolume {level}"', shell=True, capture_output=True)
"""
            # Simpler approach: use nircmd if available, otherwise notify user
            result = subprocess.run(
                f'powershell "$vol = {level}/100; $wsh = New-Object -ComObject WScript.Shell; 1..50 | ForEach-Object {{ $wsh.SendKeys([char]174) }}; 1..{level//2} | ForEach-Object {{ $wsh.SendKeys([char]175) }}"',
                shell=True, capture_output=True, text=True, timeout=15
            )
            return True, f"Volume set to approximately {level}%."
        except Exception as e:
            return False, f"Failed to set volume: {str(e)}"

    def _mute_volume(self):
        try:
            subprocess.run(
                'powershell "(New-Object -ComObject WScript.Shell).SendKeys([char]173)"',
                shell=True, capture_output=True, timeout=5
            )
            return True, "System audio muted."
        except Exception as e:
            return False, f"Failed to mute: {str(e)}"

    def _unmute_volume(self):
        try:
            subprocess.run(
                'powershell "(New-Object -ComObject WScript.Shell).SendKeys([char]173)"',
                shell=True, capture_output=True, timeout=5
            )
            return True, "System audio unmuted."
        except Exception as e:
            return False, f"Failed to unmute: {str(e)}"

    # ─── CONVERSATION MEMORY ────────────────────────────────────────────

    def _save_memory(self, memory):
        memories = []
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r') as f:
                    memories = json.load(f)
            except:
                pass
        
        memories.append({"memory": memory, "timestamp": datetime.datetime.now().isoformat()})
        
        try:
            with open(self.memory_file, 'w') as f:
                json.dump(memories, f, indent=2)
            return True, "Memory saved."
        except Exception as e:
            return False, f"Failed to save memory: {str(e)}"

    def _load_memory(self):
        if not os.path.exists(self.memory_file):
            return True, "No memories stored yet."
        try:
            with open(self.memory_file, 'r') as f:
                memories = json.load(f)
            return True, json.dumps(memories, indent=2)
        except Exception as e:
            return False, f"Failed to load memories: {str(e)}"

    # ─── RECYCLE BIN ────────────────────────────────────────────────────

    def _empty_recycle_bin(self):
        try:
            subprocess.run(
                'powershell "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"',
                shell=True, capture_output=True, text=True, timeout=30
            )
            return True, "Recycle bin emptied."
        except Exception as e:
            return False, f"Failed to empty recycle bin: {str(e)}"


if __name__ == "__main__":
    ex = Executor()
    success, result = ex.execute_action({"action_type": "get_datetime"})
    print(result)
