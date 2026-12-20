import sys, os, re, subprocess

MAX_INSTALLS = 10

class ScriptRunner:
    def __init__(self, on_output):
        self.on_output = on_output
        self.proc = None
        self._stop = False

    def _python(self):
        return sys.executable or "python3"

    def run(self, code, path=None):
        if path is None:
            path = os.path.join(os.getcwd(), "_script.py")
            with open(path, "w", encoding="utf-8") as f:
                f.write(code)
        env = os.environ.copy()
        env["PYTHONUNBUFFERED"] = "1"
        installs = 0
        while not self._stop and installs <= MAX_INSTALLS:
            self.proc = subprocess.Popen(
                [self._python(), "-u", path],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, errors="replace", env=env,
                cwd=os.path.dirname(path))
            output = []
            for line in self.proc.stdout:
                output.append(line)
                self.on_output(line)
            self.proc.wait()
            full_out = "".join(output)
            missing = self._detect_missing_module(full_out)
            if missing and installs < MAX_INSTALLS:
                installs += 1
                self.on_output(f"\n[אוטומטי] מתקין: {missing}\n")
                if self._pip_install(missing):
                    self.on_output(f"[אוטומטי] {missing} הותקנה, מריץ מחדש...\n")
                    continue
                self.on_output(f"[אוטומטי] התקנת {missing} נכשלה\n")
            break
        rc = self.proc.returncode if self.proc else "?"
        self.on_output(f"\n--- ההרצה הסתיימה (קוד: {rc}) ---\n")

    def _detect_missing_module(self, output):
        m = re.search(r"No module named '([\w\.]+)'", output)
        return m.group(1).split(".")[0] if m else None

    def _pip_install(self, package):
        try:
            r = subprocess.run(
                [self._python(), "-m", "pip", "install", package,
                 "--disable-pip-version-check", "--no-input"],
                capture_output=True, text=True, timeout=300)
            self.on_output(r.stdout[-500:])
            if r.returncode != 0:
                self.on_output(r.stderr[-500:])
            return r.returncode == 0
        except Exception as e:
            self.on_output(f"[שגיאת pip] {e}\n")
            return False

    def stop(self):
        self._stop = True
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
