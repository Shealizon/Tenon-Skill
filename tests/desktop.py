"""Test offline installation, first launch and reuse in isolated workspaces."""

import argparse
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def check(folder):
    with TemporaryDirectory(prefix="tenon desktop ") as tmp:
        base = Path(tmp)
        skill = base / "Tenon-Skill" / "skills" / "tenon"
        shutil.copytree(ROOT / "skills" / "tenon", skill)
        target = base / "wheels"
        shutil.copytree(folder, target)
        script = skill / "scripts" / "bootstrap.py"
        if not (script.parent / "SHA256SUMS").exists():
            shutil.copyfile(target / "SHA256SUMS", script.parent / "SHA256SUMS")
        data = base / "project data"
        env = dict(
            os.environ,
            TENON_SKILL_HOME=str(base / "installed"),
            TENON_HOME=str(data),
            TENON_TOOLS_HOME=str(base / "tools"),
            TENON_CODEX="/usr/bin/false",
            CODEX_HOME=str(base / "account"),
            PATH="/usr/bin:/bin",
        )
        env.pop("TENON_WHEELHOUSE", None)

        def invoke(*args, environ=env, ok=True):
            proc = subprocess.run(
                [sys.executable, script, *args],
                env=environ,
                check=False,
                cwd=tmp,
                text=True,
                stdout=subprocess.PIPE,
                timeout=90,
            )
            assert (proc.returncode == 0) == ok, (args, proc.stdout)
            return json.loads(proc.stdout)

        # A bundled local build must match the hash stored in the skill,
        # even if somebody replaced SHA256SUMS in the wheels directory.
        panel = next(target.glob("tenon_panel-*.whl"))
        original = panel.read_bytes()
        altered = original + b"broken"
        panel.write_bytes(altered)
        sums = target / "SHA256SUMS"
        manifest = sums.read_text()
        sums.write_text(
            manifest.replace(hashlib.sha256(original).hexdigest(), hashlib.sha256(altered).hexdigest())
        )
        result = invoke("open", "--no-browser", ok=False)
        assert "SHA-256" in result["error"] and not data.exists()
        panel.write_bytes(original)
        sums.write_text(manifest)

        try:
            with ThreadPoolExecutor(max_workers=3) as tasks:
                launches = list(tasks.map(lambda _: invoke("open", "--no-browser"), range(3)))
            (first,) = [item for item in launches if not item["reused"]]
            assert all(item["running"] and item["pid"] == first["pid"] for item in launches)
            assert all(item["url"] == first["url"] for item in launches)
            url = first["url"]
            assert url.startswith("http://127.0.0.1:")
            with urlopen(url + "api/capabilities", timeout=8) as request:
                features = json.load(request)
            assert features["interactive"] and features["needsSetup"] and not features["preview"]
            with urlopen(url, timeout=8) as request:
                assert b"start.js" in request.read()

            # Reopening should work even if the installer media is gone.
            target.rename(base / "old wheels")
            repeat = invoke("open", "--no-browser", "--home", str(data), "--run", "demo")
            assert repeat["pid"] == first["pid"] and repeat["url"] == url + "?run=demo"
            assert repeat["reused"] and invoke("status")["url"] == url
            assert not invoke("status", "--home", str(base / "other"))["running"]

            # Another matching installation on PATH can join the same service.
            installed = Path(invoke("check")["managed"])
            alternative = base / "alternative"
            other = dict(
                env, TENON_SKILL_HOME=str(alternative), PATH=str(installed / "bin") + ":/usr/bin:/bin"
            )
            same = invoke("open", "--no-browser", environ=other)
            assert same["pid"] == first["pid"] and same["reused"] and not alternative.exists()

            readonly = invoke("cli", "monitor", "--detach", "--json")
            try:
                assert readonly["pid"] != first["pid"]
                with urlopen(readonly["url"] + "api/capabilities", timeout=8) as request:
                    assert not json.load(request)["interactive"]
                assert not invoke("stop")["running"]
                assert not invoke("status")["running"]
                with urlopen(readonly["url"], timeout=8) as request:
                    assert request.status == 200
            finally:
                os.kill(int(readonly["pid"]), signal.SIGTERM)
        finally:
            invoke("stop")
        print("Verified wheel hashes, interactive setup, reuse, project links and read-only isolation")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheelhouse", type=Path)
    check(parser.parse_args().wheelhouse)
