"""Run a local proof through the Tenon API and retain a viewable project."""

import json
import os
import subprocess
import sys
from pathlib import Path

from tenon_runtime import Session


def main(home):
    os.environ["TENON_HOME"] = str(home)
    tenon = str(Path(sys.executable).with_name("tenon"))

    def call(*args):
        proc = subprocess.run([tenon, *args, "--json"], text=True, stdout=subprocess.PIPE, check=True)
        return json.loads(proc.stdout)

    project = call(
        "start",
        "--problem",
        "证明任意自然数 n 满足 n + 0 = n。",
        "--goal",
        "zero",
        "--system-env",
        "basic",
        "--owner",
        "human",
        "--paused",
    )
    run_id = project["id"]
    print(f"Tenon demo · {run_id}", file=sys.stderr, flush=True)
    call("role", "grant", "--run", run_id, "--name", "local", "--grant", "manager")
    call(
        "proof",
        "declare",
        "--run",
        run_id,
        "--task",
        "zero",
        "--role",
        "manager",
        "--file",
        "Main/AddZero.lean",
        "--decl",
        "Demo.addZero",
        "--header",
        "theorem Demo.addZero (n : Nat) : n + 0 = n := by",
    )
    call("role", "grant", "--run", run_id, "--name", "local", "--grant", "prover", "--task", "zero")
    with Session.open(run_id, role="prover", task="zero") as worker:
        draft = worker.call("proof.read")
        saved = worker.call(
            "proof.edit", proof="rfl", revision=draft["revision"], base=draft["base"], check=True
        )
        if not saved["check"]["ok"]:
            raise RuntimeError(str(saved["check"].get("diagnostics", "Lean check failed")))
        worker.call("proof.submit", revision=saved["revision"], base=saved["base"])
    with Session.open(run_id) as owner:
        delivery = owner.call("delivery.show")
    result = {
        "id": run_id,
        "home": str(home),
        "accepted": delivery["accepted"],
        "declarations": [item["evidence"].get("decl") for item in delivery["items"]],
    }
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["accepted"] and result["declarations"] == ["Demo.addZero"] else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
