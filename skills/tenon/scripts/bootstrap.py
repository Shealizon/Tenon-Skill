#!/usr/bin/env python3
"""Discover or install Tenon Core. Open the optional panel only on request."""

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import venv
from pathlib import Path

VERSION = "0.22.0"
TOOLCHAIN = "leanprover/lean4:v4.35.0"
SCRIPT = Path(__file__).resolve().parent
WHEELS = {
    package: f"{package.replace('-', '_')}-{VERSION}-py3-none-any.whl"
    for package in ("tenon-lean", "tenon-panel")
}
DATA = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
ROOT = Path(os.environ.get("TENON_SKILL_HOME") or DATA / "tenon-skill").expanduser().absolute()
ENV = ROOT / ("venv-" + VERSION)
BIN = ENV / "bin"
PYTHON = BIN / "python"
TENON = BIN / "tenon"
DESKTOP = BIN / "tenon-desktop"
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
        existing_desktop=shutil.which("tenon-desktop"),
        tools=tools,
        toolchain=TOOLCHAIN,
        installed_in_elan=installed,
    )


def manifest(path):
    entries = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, name = line.split(maxsplit=1)
        name = name.lstrip("*").removeprefix("./")
        if name not in WHEELS.values():
            continue
        if name in entries or not re.fullmatch("[0-9a-f]{64}", digest):
            raise RuntimeError(f"Invalid SHA-256 entry for {name} in {path}")
        entries[name] = digest
    return entries


def source(explicit):
    # A local override must be supplied by the user. Automatically discovered
    # wheels are trusted only when they match the pins shipped with the skill.
    if explicit:
        folder = Path(explicit).expanduser().resolve()
        return folder, manifest(folder / "SHA256SUMS")
    pins = manifest(SCRIPT / "SHA256SUMS")
    repo = SCRIPT.parents[2]
    dirs = [SCRIPT.parent / "wheels", repo / "wheels"]
    if repo.name == "Tenon-Skill":
        dirs.extend([repo.parent / "wheels", repo.parent / VERSION / "wheels"])
    return next((d for d in dirs if d.is_dir()), None), pins


def check_wheel(folder, name, expected):
    path = folder / name
    if path.is_symlink() or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise RuntimeError(f"Wheel missing or SHA-256 mismatch · 安装包缺失或校验失败 · {name}")


def install(panel, wheelhouse):
    # Two agents may launch the same workspace before it has an environment.
    import fcntl

    ROOT.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (ROOT / ".install.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if ENV.exists() and not (ENV / "pyvenv.cfg").is_file():
            raise RuntimeError(f"Choose an empty TENON_SKILL_HOME · 请另选安装位置 · {ENV}")
        folder, pins = source(wheelhouse)
        current = packages()
        needed = ["tenon-lean"] + (["tenon-panel"] if panel else [])
        missing = []
        for package in needed:
            name = WHEELS[package]
            digest = pins.get(name)
            if not digest:
                raise RuntimeError(f"Missing SHA-256 · 缺少校验值 · {name}")
            stamp = ENV / (package + ".sha256")
            if current.get(package) == VERSION and stamp.is_file() and stamp.read_text().strip() == digest:
                continue
            if folder:
                check_wheel(folder, name, digest)
            missing.append((package, digest, stamp))
        if missing:
            if not PYTHON.is_file() or not (BIN / "pip3").is_file():
                venv.create(ENV, with_pip=True)
            origin = (
                ["--no-index", "--find-links", str(folder)]
                if folder
                else ["--index-url", "https://pypi.org/simple"]
            )
            with tempfile.TemporaryDirectory() as tmp:
                requirements = Path(tmp) / "tenon.txt"
                requirements.write_text(
                    "".join(
                        f"{package}=={VERSION} --hash=sha256:{digest}\n" for package, digest, _ in missing
                    )
                )
                run(
                    [
                        PYTHON,
                        "-I",
                        "-m",
                        "pip",
                        "--isolated",
                        "--disable-pip-version-check",
                        "install",
                        "--no-input",
                        "--only-binary=:all:",
                        "--no-deps",
                        "--require-hashes",
                        "--force-reinstall",
                        *origin,
                        "-r",
                        requirements,
                    ],
                    stdout=sys.stderr,
                )
            if not json.loads(captured([TENON, "tools", "--all", "--json"])):
                raise RuntimeError("No Tenon tools found · 未读到 Tenon 工具目录")
            if panel:
                captured([DESKTOP, "--help"])
                captured([TENON, "monitor", "--help"])
            installed = packages()
            for package, digest, stamp in missing:
                if installed.get(package) != VERSION:
                    raise RuntimeError(f"Version mismatch · 安装版本不匹配 · {package}")
                stamp.write_text(digest + "\n")


def forward_cli(arguments):
    # Only send project material to an existing PATH installation after
    # checking its public proof tool catalogue. Never fall back to desktop.
    tool = TENON
    if not tool.is_file():
        existing = shutil.which("tenon")
        if not existing or os.getenv("TENON_WHEELHOUSE"):
            raise RuntimeError("Run core first · 请先运行 core 安装核心")
        catalog = json.loads(captured([existing, "tools", "--all", "--json"]))
        if not isinstance(catalog, list) or not any(
            isinstance(t, dict) and t.get("name") == "proof.edit" for t in catalog
        ):
            raise RuntimeError("Unrecognized Tenon CLI · 未发现兼容的 Tenon 核心")
        tool = Path(existing)
    os.execve(str(tool), [str(tool), *(arguments or ["--help"])], command_env())


def desktop(args):
    explicit = getattr(args, "wheelhouse", None) or os.getenv("TENON_WHEELHOUSE")
    executable = DESKTOP
    # Prefer a matching uv or Homebrew launcher unless an installation was
    # explicitly requested. Core-only and read-only flows remain isolated.
    if not explicit and not DESKTOP.is_file():
        existing = shutil.which("tenon-desktop")
        if existing:
            try:
                if captured([existing, "--version"]) == f"Tenon Desktop {VERSION}":
                    executable = Path(existing)
            except (subprocess.SubprocessError, OSError):
                pass
    if args.stage == "open":
        if executable == DESKTOP:
            install(True, explicit)
        flags = ["--detach"]
        if args.no_browser:
            flags.append("--no-browser")
        if args.run:
            flags.extend(["--run", args.run])
    else:
        if not executable.is_file():
            emit(available=False, running=None, pid=None, url=None, reused=False)
            return
        flags = ["--" + args.stage]
    if args.home:
        flags.extend(["--home", args.home])
    os.execve(str(executable), [str(executable), *flags, "--json"], command_env())


def lean():
    if not shutil.which("elan", path=command_env()["PATH"]):
        if ELAN_BIN.exists() and any(ELAN_BIN.iterdir()):
            raise RuntimeError(
                "Repair your existing Elan installation · 已有 Elan 安装，请先修复其可执行文件"
            )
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
        line.partition(" ")[0] == TOOLCHAIN for line in captured(["elan", "toolchain", "list"]).splitlines()
    ):
        run(["elan", "toolchain", "install", TOOLCHAIN], stdout=sys.stderr)
    emit(
        lean=captured(["elan", "run", TOOLCHAIN, "lean", "--version"]),
        lake=captured(["elan", "run", TOOLCHAIN, "lake", "--version"]),
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    stages = cli.add_subparsers(required=True, dest="stage")
    for key in ("check", "core", "lean", "demo", "panel", "open", "status", "stop"):
        parser = stages.add_parser(key)
        if key in {"open", "panel", "core"}:
            parser.add_argument("--wheelhouse", help="trusted local wheels and SHA256SUMS")
        if key in {"open", "status", "stop"}:
            parser.add_argument("--home", help="Tenon workspace")
        if key == "open":
            parser.add_argument("--run", help="open a specific project")
            parser.add_argument(
                "--no-browser",
                action="store_true",
                help="print the URL without opening it",
            )
    stages.add_parser("cli", add_help=False, help="forward remaining arguments to tenon")
    passthrough = sys.argv[1:2] == ["cli"]
    args = cli.parse_args(sys.argv[1:2] if passthrough else None)
    if sys.version_info < (3, 9) or platform.system() not in {"Darwin", "Linux"}:
        raise RuntimeError(
            "Requires macOS or Linux and Python 3.9+ · 需要 macOS 或 Linux 和 Python 3.9 以上版本"
        )
    if args.stage == "check":
        inspect()
    elif args.stage in {"core", "panel"}:
        install(args.stage == "panel", args.wheelhouse or os.getenv("TENON_WHEELHOUSE"))
        inspect()
    elif args.stage in {"open", "status", "stop"}:
        desktop(args)
    elif args.stage == "lean":
        lean()
    elif args.stage == "demo":
        if not TENON.is_file():
            raise RuntimeError("Run core first · 请先运行 core 安装核心")
        run([PYTHON, "-I", Path(__file__).with_name("demo.py"), ROOT / "demo"])
    else:
        forward_cli(sys.argv[2:])


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, subprocess.SubprocessError, ValueError) as error:
        emit(ok=False, error=str(error))
        sys.exit(1)
