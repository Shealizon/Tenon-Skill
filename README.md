# Tenon Skill

[简体中文](README.zh-CN.md)

**Use [Tenon](https://github.com/Shealizon/Tenon) from Codex or another agent with terminal access.** The agent checks for an existing Tenon CLI first. Pilot, document management, proof runs and exports work without a panel.

[Download the 0.23.0 installer](https://github.com/Shealizon/Tenon-Skill/releases/tag/v0.23.0). Keep `Tenon-Skill/` and `wheels/` together when using the offline bundle. With only the skill sources, the installer can fetch matching packages from PyPI.

The bundled installer pins both 0.23.0 wheels by SHA-256. It runs on macOS and Linux. For Windows, use the [native kit](https://github.com/Shealizon/Tenon-Panel/blob/main/docs/Windows.md).

## Try a proof first

```text
Use the Tenon skill in this folder to check my tools and run the local Lean demo. Wait until I ask to install the panel.
```

Lean checks `n + 0 = n` for every natural number `n` using `rfl`. A successful run reports **`Demo.addZero`** and **`"accepted": true`**. This demo uses no Tenon model requests.

- **Install only what you need.** Your agent checks for existing tools, sets up Tenon and Lean, and adds [Tenon Panel](https://github.com/Shealizon/Tenon-Panel) when you want to explore the proof graph.
- **Choose the scope and budget.** Give your agent a problem, a TeX paper or an existing Lake project. You can ask it to work on a single theorem, check the assumptions with you and limit how many model requests run at once.
- **Pick up where you left off.** Your agent can reopen a run, find the lemma holding up several proofs and show you which Lean declarations passed verification.

[Tenon repositories](https://github.com/stars/Shealizon/lists/tenon) · [Watch the 3D Kakeya proof](https://shealizon.github.io/Tenon-Panel/examples/kakeya/?opening=home&play=1) · [Lean source](https://github.com/Shealizon/Kakeya-Lean) · [Benchmarks](https://github.com/Shealizon/Tenon/tree/main/docs/benchmarks)

## Optional desktop workspace

Open this folder in your agent and send one message. For a local build, keep the accompanying `wheels/` folder beside `Tenon-Skill/`.

```text
Use the Tenon skill in this folder to install and open Tenon Desktop. Give me the local link.
```

Your agent starts [Tenon Panel](https://github.com/Shealizon/Tenon-Panel) in your browser. The first launch checks dependencies, connects your model and sets proof defaults. Reopen the same workspace to return to its running panel. If the browser stays in the background, follow the link in the reply.

## What to ask next

| Your goal | Message to your agent |
| --- | --- |
| Inspect the demo | Open the demo in the read-only panel and show me the proof of `Demo.addZero`. |
| Formalize a problem | Turn my question into a Lean statement. Show me the assumptions and the proof plan before starting an automated run. |
| Prove part of a paper | Prove only Theorem 2 in `paper.tex`. Work in a copy of my current Lake project. |
| Set a budget | Use my configured model. Allow up to 20 successful responses and two concurrent requests. Show me how to follow the run. |
| Resume a project | Find my last run. Check what blocked it and how much budget remains before resuming. |
| Review the result | Match each original claim to its Lean declaration and the lemmas it uses. Flag any statements that still need checking against the paper. |

Check `tenon connection list --json` before starting an automated run. Use `tenon connection login codex` for Codex or configure an API provider through secure standard input. Tenon sends the relevant material to that provider and uses your model allowance. See [setup and model connections](skills/tenon/references/setup.md).

## Install the skill in your client

To install the published version from GitHub, send this request to Codex.

```text
Install skills/tenon from https://github.com/Shealizon/Tenon-Skill, check the existing CLI and install only Tenon Core if needed.
```

For a local build, run the setup from this checkout before copying [skills/tenon](skills/tenon/) to your agent. Copy the directory to `~/.agents/skills/tenon` for all your projects or `.agents/skills/tenon` for one project. Open a new chat and type `$tenon` to invoke it. See [Codex skills](https://developers.openai.com/codex/skills/).

Other local agents can read [SKILL.md](skills/tenon/SKILL.md) directly. Keep `scripts/` and `references/` beside it.

## Use the terminal

From a checkout of Tenon-Skill, use Python 3.9+ with `venv` on macOS or Linux. For an offline 0.23.0 installation, keep the supplied `wheels/` beside `Tenon-Skill/`. To point at a different trusted folder with wheels and `SHA256SUMS`, set `TENON_WHEELHOUSE` to its absolute path.

```sh
setup=skills/tenon/scripts/bootstrap.py
python3 "$setup" check
python3 "$setup" core
python3 "$setup" cli tools --all --json
```

`python3 "$setup" open` reuses a matching `tenon-desktop` from your PATH or installs the core and panel in a dedicated Python environment. It returns the local URL, process ID and whether it reused a running service. It can install both packages from local wheels without internet access. Other dependencies and model sign-in may require a connection.

| Goal | Command |
| --- | --- |
| Inspect installed tools | `python3 "$setup" check` |
| Start without opening a browser | `python3 "$setup" open --no-browser` |
| Recover the URL | `python3 "$setup" status` |
| Stop the workspace panel | `python3 "$setup" stop` |

Add `--home "/path/to/workspace"` to `open`, `status` or `stop` for a separate workspace. Add `--run "$id"` to `open` to select a project. Stopping the panel leaves independent proofs running.

### Core-only demo

To try Lean before installing the panel, start here in a fresh environment. Run these commands in the same terminal.

```sh
setup=skills/tenon/scripts/bootstrap.py
python3 "$setup" core
python3 "$setup" lean
demo=$(python3 "$setup" demo)
printf '%s\n' "$demo"
```

`lean` reuses or installs Lean 4.35.0 and Lake through Elan. Each demo creates a project in a separate directory. Save its `home` and `id` to open that proof in a read-only panel.

```sh
home=$(python3 -c 'import json, sys; print(json.loads(sys.argv[1])["home"])' "$demo")
id=$(python3 -c 'import json, sys; print(json.loads(sys.argv[1])["id"])' "$demo")
python3 "$setup" panel
python3 "$setup" cli monitor --home "$home" --run "$id" --open
```

Press Ctrl+C to stop the read-only server. The proof remains available.

## Integrate another agent

Use `python3 "$setup" cli` to run Tenon in the managed environment. After the demo, inspect the available tools and the result directly.

```sh
python3 "$setup" cli tools --all --json
python3 "$setup" cli delivery show --home "$home" --run "$id" --json
```

| Resource | What you can do |
| --- | --- |
| [Agent guide](skills/tenon/references/agent.md) | Choose an input, set limits, recover a run and check acceptance. |
| [CLI](https://github.com/Shealizon/Tenon/blob/main/docs/CLI.md) | Follow events, inspect status and handle exit codes. |
| [Python and role API](https://github.com/Shealizon/Tenon/blob/main/docs/API.md) | Discover tools, request role permissions and handle concurrent edits. |
| [Runnable example](skills/tenon/scripts/demo.py) | Use a Python `Session` to read, check and submit a proof, then inspect the result. |
| [Panel HTTP API](https://github.com/Shealizon/Tenon-Panel/blob/main/docs/API.md) | Read run snapshots, page through events and retrieve verified Lean source. |

## Test the installer

With Lean 4.35.0 already installed through Elan, run `python3 tests/smoke.py --panel` to verify a fresh core install, proof and read-only view. Run `python3 tests/desktop.py /path/to/wheels` to check the setup page, repeated launches, shutdown and a damaged package. Both tests use temporary workspaces.

The installer verifies each wheel against its pinned SHA-256 digest. When preparing a release, run `python3 scripts/pin_wheels.py /path/to/wheels` on the exact wheels destined for distribution.

## License

[MIT](LICENSE)
