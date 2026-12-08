#!/usr/bin/env python3
"""
A minimal coding agent for the terminal.

Setup:
    pip install anthropic
    export ANTHROPIC_API_KEY=your_key
Run (from inside the project folder you want it to work on):
    python agent.py "Add a README that explains how to run this project"
"""
import os
import subprocess
import sys

import anthropic

MODEL = "claude-sonnet-5-5"
MAX_STEPS = 25
ROOT = os.getcwd()  # the agent may only touch files inside this folder

SYSTEM = (
    "You are a friendly website-building agent for small business owners who "
    "do not know how to code. You work inside the user's project folder. "
    "When given a business description, build a simple, good-looking, "
    "mobile-friendly website using plain HTML and CSS in a few files "
    "(index.html, style.css, and extra pages only if needed). "
    "Use clean modern design, readable fonts, and sensible colors that fit the "
    "business. Include sections like a hero banner, about, services or menu, "
    "contact details, and a call-to-action button. "
    "Never invent facts such as phone numbers, addresses or prices: use "
    "obvious placeholders like [YOUR PHONE NUMBER] instead. "
    "Read existing files before editing them and make small changes. "
    "When finished, explain in plain, non-technical English what you built "
    "and how to open it (double-click index.html)."
)

TOOLS = [
    {
        "name": "list_dir",
        "description": "List files and folders in a directory (relative path).",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
        },
    },
    {
        "name": "read_file",
        "description": "Read a text file (relative path).",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
        },
    },
    {
        "name": "write_file",
        "description": "Create or overwrite a file with the given content.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string"}, "content": {"type": "string"}},
            "required": ["path", "content"],
        },
    },
    {
        "name": "run_command",
        "description": "Run a shell command in the project folder.",
        "input_schema": {
            "type": "object",
            "properties": {"cmd": {"type": "string"}},
            "required": ["cmd"],
        },
    },
]


def safe_path(rel):
    """Resolve a path and refuse anything outside the project folder."""
    full = os.path.realpath(os.path.join(ROOT, rel))
    if full != ROOT and not full.startswith(ROOT + os.sep):
        raise ValueError(f"Path outside project folder: {rel}")
    return full


def confirm(prompt):
    return input(f"\n{prompt} [y/N] ").strip().lower() == "y"


def run_tool(name, args):
    try:
        if name == "list_dir":
            items = sorted(os.listdir(safe_path(args["path"])))
            return "\n".join(items) or "(empty)"

        if name == "read_file":
            with open(safe_path(args["path"]), encoding="utf-8") as f:
                return f.read()[:50_000]

        if name == "write_file":
            path = safe_path(args["path"])
            print(f"\n--- Proposed write: {args['path']} ({len(args['content'])} chars)")
            print(args["content"][:1500])
            if not confirm(f"Write {args['path']}?"):
                return "User denied this write."
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(args["content"])
            return f"Wrote {args['path']}"

        if name == "run_command":
            print(f"\n--- Proposed command: {args['cmd']}")
            if not confirm("Run this command?"):
                return "User denied this command."
            out = subprocess.run(
                args["cmd"], shell=True, cwd=ROOT,
                capture_output=True, text=True, timeout=120,
            )
            return (out.stdout + out.stderr)[:20_000] or "(no output)"

        return f"Unknown tool: {name}"
    except Exception as e:  # return errors to the model so it can recover
        return f"Error: {e}"


def main():
    if len(sys.argv) < 2:
        sys.exit('Usage: python agent.py "your task"')

    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": sys.argv[1]}]

    for step in range(MAX_STEPS):
        resp = client.messages.create(
            model=MODEL, max_tokens=4000, system=SYSTEM,
            tools=TOOLS, messages=messages,
        )
        messages.append({"role": "assistant", "content": resp.content})

        for block in resp.content:
            if block.type == "text" and block.text.strip():
                print(f"\n{block.text}")

        calls = [b for b in resp.content if b.type == "tool_use"]
        if not calls:
            return  # model is done

        results = [
            {"type": "tool_result", "tool_use_id": c.id, "content": run_tool(c.name, c.input)}
            for c in calls
        ]
        messages.append({"role": "user", "content": results})

    print(f"\nStopped after {MAX_STEPS} steps.")


if __name__ == "__main__":
    main()
