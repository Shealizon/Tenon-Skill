"""Exercise a fresh install without a model or the user's run directory."""

import argparse
import json
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen

SCRIPT = Path(__file__).resolve().parents[1] / "skills/tenon/scripts/bootstrap.py"


def check(panel):
    with tempfile.TemporaryDirectory(prefix="tenon test ") as tmp:
        env = dict(
            os.environ,
            TENON_SKILL_HOME=tmp,
            TENON_HOME=str(Path(tmp) / "research"),
            TENON_CODEX="/usr/bin/false",
            CODEX_HOME=str(Path(tmp) / "account"),
        )

        def invoke(*args):
            result = subprocess.run(
                [sys.executable, SCRIPT, *args],
                cwd=tmp,
                env=env,
                text=True,
                stdout=subprocess.PIPE,
                check=True,
            )
            return json.loads(result.stdout)

        assert not invoke("check")["packages"]
        base = invoke("core")
        assert set(base["packages"]) == {"tenon-lean"}
        assert invoke("core")["packages"] == base["packages"]
        assert any(t["name"] == "proof.edit" for t in invoke("cli", "tools", "--all", "--json"))
        # Reuse the core-only installation from a different, empty skill home.
        # No dependency discovery or implicit Desktop launch via bare "tenon".
        other = Path(tmp) / "uninstalled"
        isolated = dict(
            env,
            TENON_SKILL_HOME=str(other),
            PATH=str(Path(base["managed"]) / "bin") + os.pathsep + env["PATH"],
        )
        isolated.pop("TENON_WHEELHOUSE", None)

        def discover(*args):
            return subprocess.check_output([sys.executable, SCRIPT, *args], cwd=tmp, env=isolated, text=True)

        assert json.loads(discover("check"))["existing_cli"]
        assert "--help" in discover("cli")
        assert json.loads(discover("cli", "tools", "--all", "--json"))
        assert not other.exists()
        if not base["installed_in_elan"]:
            raise SystemExit("The smoke test requires the pinned Lean toolchain in Elan.")
        invoke("lean")
        demo = invoke("demo")
        assert demo["accepted"] and demo["declarations"] == ["Demo.addZero"]
        assert not Path(env["TENON_HOME"]).exists()
        target = ["--home", demo["home"], "--run", demo["id"]]
        result = invoke("cli", "delivery", "show", *target, "--json")
        assert result["accepted"] and result["counts"]["proved"] == 1
        print("Core-only proof passed")
        if not panel:
            return
        installed = invoke("panel")["packages"]
        assert installed == {"tenon-lean": "0.22.0", "tenon-panel": "0.22.0"}
        assert invoke("panel")["packages"] == installed
        server = invoke("cli", "monitor", *target, "--detach", "--json")
        try:
            assert urlsplit(server["url"]).hostname == "127.0.0.1"
            with urlopen(server["url"], timeout=15) as response:
                html = response.read().decode("utf-8")
            assert '<html lang="en">' in html and 'src="/panel.js"' in html
            for asset in ("panel.js", "i18n.js", "locale.css", "budget.js"):
                with urlopen(urljoin(server["url"], "/" + asset), timeout=15) as response:
                    assert response.status == 200 and response.read()
            address = urljoin(server["url"], "/api/runs/" + demo["id"])
            with urlopen(address, timeout=15) as response:
                view = json.load(response)
            assert view["id"] == demo["id"] and not view.get("interactive")
            assert view["delivery"]["accepted"] and view["state"] == "completed"
            print("Read-only panel loaded the same completed project")
        finally:
            os.kill(int(server["pid"]), signal.SIGTERM)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", action="store_true", help="also install and check Tenon Panel")
    check(parser.parse_args().panel)
