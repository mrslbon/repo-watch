#!/usr/bin/env python3

import os
import subprocess
import sys
from datetime import datetime


def run_git_command(repo_path, args):
    """Runs a git command in the given directory and returns cleaned output."""
    try:
        result = subprocess.run(
            ["git", "-C", repo_path] + args,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        return "ERROR"
    except FileNotFoundError:
        print("Error: 'git' is not installed or not in PATH.", file=sys.stderr)
        sys.exit(1)


def scan_repositories(base_dir):
    """Finds subdirectories containing a .git folder and gathers info."""
    repos_info = []

    if not os.path.isdir(base_dir):
        print(f"Directory not found: {base_dir}")
        return repos_info

    for entry in sorted(os.listdir(base_dir)):
        full_path = os.path.join(base_dir, entry)
        git_dir = os.path.join(full_path, ".git")

        if os.path.isdir(full_path) and os.path.isdir(git_dir):
            branch = run_git_command(full_path, ["rev-parse", "--abbrev-ref", "HEAD"])
            status_output = run_git_command(full_path, ["status", "--short"])

            is_clean = (status_output == "")
            repos_info.append({
                "name": entry,
                "branch": branch,
                "clean": is_clean,
                "changes_count": 0 if is_clean else len(status_output.splitlines())
            })

    return repos_info


def write_report(repos, output_file="report.txt"):
    """Writes a formatted summary report to a text file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(f"=== Git Repository Watch Report ({timestamp}) ===\n")
        f.write(f"Total repositories found: {len(repos)}\n\n")

        for repo in repos:
            state = "CLEAN" if repo["clean"] else f"DIRTY ({repo['changes_count']} files)"
            f.write(f"- {repo['name']:<25} | Branch: {repo['branch']:<15} | Status: {state}\n")

    print(f"Report saved to {output_file}")


def main():
    # Default to current directory if no argument is passed
    target_dir = sys.argv[1] if len(sys.argv) > 1 else "."

    print(f"Scanning '{os.path.abspath(target_dir)}'...")
    repos = scan_repositories(target_dir)

    if not repos:
        print("No Git repositories found in that directory.")
        sys.exit(0)

    write_report(repos)


if __name__ == "__main__":
    main()
