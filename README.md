# AIASE Skill Portfolio

This repository contains my final project for the AIASE 2026 course. The project builds several verifiable Hermes Agent skills with deterministic helper scripts, local test data, and self-checking workflows.

The codebase is based on the course starter repository from Netdb-NCKU and was developed in a GitHub Classroom repository before being prepared as a personal project archive.

## Project Overview

The project focuses on making LLM-driven skills more reliable by pairing model reasoning with file-based output contracts and deterministic Python validation.

Implemented skills:

- `skills/text2sql-Bigtooth123/`: converts natural language questions into SQLite SQL and validates the generated query before writing the final result.
- `skills/code-author-Bigtooth123/`: generates compact Python implementations for pairwise coding tasks.
- `skills/bug-hunter-Bigtooth123/`: reviews candidate Python code and reports structured bug findings.
- `skills/open-netpath-Bigtooth123/`: diagnoses natural-language network access requests by extracting IPs and ports, then applying a local firewall rule engine.

Reference skills from the course starter are kept under `skills/reference-*` for local comparison and testing.

## Repository Structure

```text
.
├── README.md
├── requirements.txt
├── run_dev.py
├── verify_repo.py
├── PAIRWISE_ROLE.md
├── OPEN_TRACK.md
├── report.md
├── docs/
│   ├── hermes-config.example.yaml
│   └── hermes-env.example
├── skills/
│   ├── text2sql-Bigtooth123/
│   ├── code-author-Bigtooth123/
│   ├── bug-hunter-Bigtooth123/
│   ├── open-netpath-Bigtooth123/
│   └── reference-*/
├── dev_set/
│   ├── basic/
│   └── pairwise/
└── tests/
```

## Setup

Install the local development dependencies:

```bash
python -m pip install -r requirements.txt
```

For Hermes-based runs, configure the example files in `docs/` locally:

- `docs/hermes-config.example.yaml`
- `docs/hermes-env.example`

Do not commit real API keys, LiteLLM tokens, or local `.env` files.

## Local Checks

Run the repository checks:

```bash
python verify_repo.py --github-id Bigtooth123
pytest
```

Build the local SQLite dev databases before running the Basic Track harness:

```bash
python dev_set/basic/build_dbs.py
python run_dev.py --skill text2sql-Bigtooth123 --track basic
```

Run Pairwise skill checks:

```bash
python run_dev.py --skill code-author-Bigtooth123 --track pairwise --role code-author
python run_dev.py --skill bug-hunter-Bigtooth123 --track pairwise --role bug-hunter
```

## Open Track Example

The Open Track skill diagnoses firewall reachability from a natural-language request:

```bash
hermes chat --toolsets skills,terminal --yolo -Q -q '/open-netpath-Bigtooth123 {"task_id": "diag_001", "description": "外部使用者 8.8.8.8 想要存取我們的網頁伺服器 192.168.1.10 的 HTTPS 服務。"}'
```

The skill writes a JSON result through `AIASE_RESULT_PATH`, including `src_ip`, `dst_ip`, `port`, `verdict`, `rule_hit`, `rationale`, and `confidence`.

## Notes

- Generated artifacts such as `dev_run_results/`, SQLite build outputs, `verify_report.json`, caches, and local env files are ignored by Git.
- Course evaluation details are preserved in `PAIRWISE_ROLE.md`, `OPEN_TRACK.md`, and `report.md` for historical context.
- This repository is intended as a personal archive and portfolio version of the submitted classroom project.
