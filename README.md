# Tenon Skill

[简体中文](README.zh-CN.md)

**Tenon Skill lets you use [Tenon](https://github.com/Shealizon/Tenon), a multi-agent Lean 4 proof framework, from your existing coding agent.** Paste this request into Codex or another agent that can run commands on your computer.

```text
Install skills/tenon from https://github.com/Shealizon/Tenon-Skill. Check my setup and run the local Lean demo without calling a model. Ask me before installing the panel.
```

The demo proves `n + 0 = n` for every natural number `n` using `rfl`. Look for **`Demo.addZero`** and **`"accepted": true`** in the result. Tenon runs this proof locally without using model credits.

- **Install only what you need.** Your agent checks for existing tools, sets up Tenon and Lean, and adds [Tenon Panel](https://github.com/Shealizon/Tenon-Panel) when you want to explore the proof graph.
- **Choose the scope and budget.** Give your agent a problem, a TeX paper or an existing Lake project. You can ask it to work on a single theorem, check the assumptions with you and limit how many model requests run at once.
- **Pick up where you left off.** Your agent can reopen a run, find the lemma holding up several proofs and show you which Lean declarations passed verification.

[Tenon repositories](https://github.com/stars/Shealizon/lists/tenon) · [Watch the 3D Kakeya proof](https://shealizon.github.io/Tenon-Panel/examples/kakeya/?opening=home&play=1) · [Lean source](https://github.com/Shealizon/Kakeya-Lean) · [Benchmarks](https://github.com/Shealizon/Tenon/tree/main/docs/benchmarks)

## What to ask next

| Your goal | Message to your agent |
| --- | --- |
| Inspect the demo | Open the demo in the read-only panel and show me the proof of `Demo.addZero`. |
| Formalize a problem | Turn my question into a Lean statement. Show me the assumptions and the proof plan before starting an automated run. |
| Prove part of a paper | Prove only Theorem 2 in `paper.tex`. Work in a copy of my current Lake project. |
| Set a budget | Use my configured model. Allow up to 20 successful responses and two concurrent requests. Show me how to follow the run. |
| Resume a project | Find my last run. Check what blocked it and how much budget remains before resuming. |
| Review the result | Match each original claim to its Lean declaration and the lemmas it uses. Flag any statements that still need checking against the paper. |

For automated runs, use a signed-in Codex CLI or add an API connection in the interactive panel under **Pilot settings → Model connections** (Pilot 设置 → 模型连接). Select the connection and model under **Default model** (默认模型). Tenon sends the relevant material to that provider and uses your model allowance. See [setup and model connections](skills/tenon/references/setup.md).

## Install the skill in your client

In Codex, ask Skill Installer to install [skills/tenon](https://github.com/Shealizon/Tenon-Skill/tree/main/skills/tenon). You can also copy that directory to `~/.agents/skills/tenon` for all your projects or `.agents/skills/tenon` for one project. Open a new chat and type `$tenon` to invoke it. See [Codex skills](https://developers.openai.com/codex/skills/).

Other local agents can read [SKILL.md](skills/tenon/SKILL.md) directly. Keep `scripts/` and `references/` beside it.

## Run the demo yourself

Use macOS or Linux with Git, Python 3.9 or later and an internet connection for the initial downloads. Run the steps in the same terminal.

### 1. Download the skill and check your setup

```sh
git clone https://github.com/Shealizon/Tenon-Skill.git
cd Tenon-Skill
setup=skills/tenon/scripts/bootstrap.py
python3 "$setup" check
```

`check` lists the tools it finds. The installer keeps its Python environment separate from your existing projects.

### 2. Install the core and verify a proof

```sh
python3 "$setup" core
python3 "$setup" lean
demo=$(python3 "$setup" demo)
printf '%s\n' "$demo"
```

`core` installs Tenon 0.18.0. `lean` reuses or installs Lean 4.35.0 and Lake through Elan. Each `demo` creates a new run in a separate demo directory. The result includes the data directory (`home`) and run ID (`id`). Once you see `"accepted": true`, save these values in your shell to reopen the same proof.

```sh
home=$(python3 -c 'import json, sys; print(json.loads(sys.argv[1])["home"])' "$demo")
id=$(python3 -c 'import json, sys; print(json.loads(sys.argv[1])["id"])' "$demo")
```

### 3. Open the proof graph when you want it

```sh
python3 "$setup" panel
python3 "$setup" cli monitor --home "$home" --run "$id" --open
```

The panel opens the demo in read-only mode. It starts in English. Choose **中文** in the header to switch to Simplified Chinese or **EN** to switch back. Press Ctrl+C in the terminal to stop the local server. The saved proof stays available. For a new project with Pilot, run `python3 "$setup" cli monitor --interactive --open`.

The installer pins the core and the optional panel (0.18.2) to specific GitHub commits and verifies each download against its SHA-256 digest.

## Integrate another agent

Use `python3 "$setup" cli` to run Tenon in the managed environment. After step 2 you can inspect the available tools and check the demo result directly.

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

From the repository root, run `python3 tests/smoke.py` with Lean 4.35.0 already installed through Elan. The test installs the core in a temporary directory and checks the proof. Add `--panel` to install the panel afterwards and verify that it loads the same completed run.

## License

[MIT](LICENSE)
