#!/usr/bin/env python3
"""Install pinned Tenon sources in a dedicated environment and run its CLI."""

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import venv
from pathlib import Path

CORE_VERSION = "0.18.0"
TOOLCHAIN = "leanprover/lean4:v4.35.0"
# Each code revision is independent of subsequent documentation edits.
RELEASES = {
    "tenon-lean": (
        "Tenon",
        CORE_VERSION,
        "feb10d17416d9a0015020843ff5cbbc818a19291",
        "0575a61dac884444dbc510ed5810f61169feb17ab30798ca20ca02a6fe861393",
    ),
    "tenon-panel": (
        "Tenon-Panel",
        "0.18.3",
        "94f52e1057695e09eb365b88cce97edd8c998389",
        "c3435f1d707d80e9ee5219e8d3ef44550d9430d5048ceded088a33e964184b06",
    ),
}
DATA = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
ROOT = Path(os.environ.get("TENON_SKILL_HOME") or DATA / "tenon-skill").expanduser().absolute()
ENV = ROOT / ("venv-" + CORE_VERSION)
BIN = ENV / "bin"
PYTHON = BIN / "python"
TENON = BIN / "tenon"
ELAN_BIN = Path(os.environ.get("ELAN_HOME") or Path.home() / ".elan") / "bin"


def emit(**fields):
    print(json.dumps(fields, ensure_ascii=False), flush=True)


def command_env():
    env = os.environ.copy()
    env.pop("PYTHONHOME", None)
    env.pop("PYTHONPATH", None)
    env["PATH"] = os.pathsep.join((str(BIN), str(ELAN_BIN), env.get("PATH", os.defpath)))
    return env


def run(args, **options):
    return subprocess.run(args, env=command_env(), text=True, check=True, **options)


def captured(args):
    return run(args, capture_output=True, timeout=25).stdout.strip()


def packages():
    if not (ENV / "pyvenv.cfg").is_file() or not PYTHON.is_file():
        return {}
    return json.loads(
        captured(
            [
                PYTHON,
                "-I",
                "-c",
                (
                    "import importlib.metadata as m,json;"
                    "print(json.dumps({d.metadata['Name'].lower():d.version for d in m.distributions() "
                    "if d.metadata['Name'].lower() in ('tenon-lean','tenon-panel')}))"
                ),
            ]
        )
    )


def inspect():
    path = command_env()["PATH"]
    tools = {key: shutil.which(key, path=path) for key in ("elan", "lean", "lake", "codex")}
    installed = None
    if tools["elan"]:
        installed = any(
            line.partition(" ")[0] == TOOLCHAIN
            for line in captured([tools["elan"], "toolchain", "list"]).splitlines()
        )
    emit(
        platform=platform.system(),
        python=platform.python_version(),
        managed=str(ENV),
        packages=packages(),
        existing_cli=shutil.which("tenon"),
        tools=tools,
        toolchain=TOOLCHAIN,
        installed_in_elan=installed,
    )


def install(panel=False):
    if ENV.exists() and not (ENV / "pyvenv.cfg").is_file():
        raise RuntimeError(f"请为 TENON_SKILL_HOME 选择空目录，已保留 {ENV}")
    if not PYTHON.is_file():
        venv.create(ENV, with_pip=True)
    required = ["tenon-lean"] + (["tenon-panel"] if panel else [])
    for package in required:
        repo, version, rev, digest = RELEASES[package]
        if packages().get(package) != version:
            url = f"https://codeload.github.com/Shealizon/{repo}/zip/{rev}#sha256={digest}"
            run(
                [
                    PYTHON,
                    "-I",
                    "-m",
                    "pip",
                    "--disable-pip-version-check",
                    "install",
                    "--no-input",
                    "--no-deps",
                    url,
                ],
                stdout=sys.stderr,
            )
        if packages().get(package) != version:
            raise RuntimeError(f"{package} 版本未通过检查")
    if not json.loads(captured([TENON, "tools", "--all", "--json"])):
        raise RuntimeError("未读到 Tenon 工具目录")
    if panel:
        captured([BIN / "tenon-panel", "--help"])
        captured([TENON, "monitor", "--help"])
    inspect()


def lean():
    if not shutil.which("elan", path=command_env()["PATH"]):
        if ELAN_BIN.exists() and any(ELAN_BIN.iterdir()):
            raise RuntimeError("已有 Elan 安装，请先修复其可执行文件")
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "elan-init.sh"
            run(
                [
                    "curl",
                    "--fail",
                    "--silent",
                    "--show-error",
                    "--location",
                    "--proto",
                    "=https",
                    "--proto-redir",
                    "=https",
                    "https://elan.lean-lang.org/elan-init.sh",
                    "--output",
                    script,
                ]
            )
            run(
                ["sh", script, "-y", "--no-modify-path", "--default-toolchain", "none"],
                stdout=sys.stderr,
            )
    if not any(
        line.partition(" ")[0] == TOOLCHAIN
        for line in captured(["elan", "toolchain", "list"]).splitlines()
    ):
        run(["elan", "toolchain", "install", TOOLCHAIN], stdout=sys.stderr)
    emit(
        lean=captured(["elan", "run", TOOLCHAIN, "lean", "--version"]),
        lake=captured(["elan", "run", TOOLCHAIN, "lake", "--version"]),
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=["check", "core", "lean", "demo", "panel", "cli"])
    cli.add_argument("args", nargs=argparse.REMAINDER, help="arguments after cli are passed to tenon")
    args = cli.parse_args()
    if args.args and args.stage != "cli":
        cli.error("仅 cli 接受额外参数")
    if sys.version_info < (3, 9) or platform.system() not in {"Darwin", "Linux"}:
        raise RuntimeError("需要 macOS 或 Linux 和 Python 3.9 以上版本")
    if args.stage == "check":
        inspect()
    elif args.stage in {"core", "panel"}:
        install(args.stage == "panel")
    elif args.stage == "lean":
        lean()
    elif not TENON.is_file():
        raise RuntimeError("请先运行 core 安装核心")
    elif args.stage == "demo":
        run([PYTHON, "-I", Path(__file__).with_name("demo.py"), ROOT / "demo"])
    else:
        os.execve(str(TENON), [str(TENON), *args.args], command_env())


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, subprocess.SubprocessError, ValueError) as error:
        emit(ok=False, error=str(error))
        sys.exit(1)
