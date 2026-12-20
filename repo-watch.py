#!/usr/bin/env python3
import os
import subprocess
import sys
from datetime import datetime

def run_git(repo_path, args):
    try:
        result = subprocess.run(
            ["git", "-C", repo_path] + args,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        return "ERROR"
    except FileNotFoundError:
        print("Erro: git não encontrado no PATH.", file=sys.stderr)
        sys.exit(1)


def scan_repositories(base_dir):
    repos = []
    if not os.path.isdir(base_dir):
        print(f"Diretório inválido: {base_dir}")
        return repos

    for entry in sorted(os.listdir(base_dir)):
        full_path = os.path.join(base_dir, entry)
        if os.path.isdir(os.path.join(full_path, ".git")):
            branch = run_git(full_path, ["rev-parse", "--abbrev-ref", "HEAD"])
            status = run_git(full_path, ["status", "--short"])
            is_clean = status == ""
            repos.append({
                "name": entry,
                "branch": branch,
                "clean": is_clean,
                "changes": 0 if is_clean else len(status.splitlines()),
            })
    return repos

def write_report(repos, output_file="report.txt"):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(f"=== Repo Watch Report ({timestamp}) ===\n")
        f.write(f"Total: {len(repos)}\n\n")
        for r in repos:
            state = "CLEAN" if r["clean"] else f"DIRTY ({r['changes']} arq.)"
            f.write(f"- {r['name']:<25} | Branch: {r['branch']:<15} | {state}\n")
    print(f"Relatório salvo em {output_file}")

def main():
    args = sys.argv[1:]
    dirty_only = "--dirty-only" in args
    paths = [a for a in args if a != "--dirty-only"]
    target_dir = paths[0] if paths else "."

    repos = scan_repositories(target_dir)
    if dirty_only:
        repos = [r for r in repos if not r["clean"]]

    if not repos:
        print("Nenhum repositório correspondente encontrado.")
        return

    write_report(repos)


if __name__ == "__main__":
    main()
