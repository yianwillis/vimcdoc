#!/usr/bin/env python3
"""Build and check the Vim help HTML without A-A-P."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "doc"
TOOLS = ROOT / "devel" / "tools"
BUILD = ROOT / "build"
HTML = BUILD / "html"
MARKER = ".vimcdoc-html-build"
CANONICAL = "https://yianwillis.github.io/vimcdoc/doc"
ASSETS = ("vim-stylesheet.css", "vimcdoc.js")


def sources():
    files = sorted(DOC.glob("*.cnx"))
    if not files:
        raise RuntimeError("No .cnx files found in doc/")
    return files


def remove_build():
    if HTML.is_symlink():
        raise RuntimeError(f"Refusing to remove symlink: {HTML}")
    if HTML.exists():
        if not (HTML / MARKER).is_file():
            raise RuntimeError(f"Refusing to remove unmarked directory: {HTML}")
        shutil.rmtree(HTML)


def convert(output, banner=True):
    output.mkdir(parents=True, exist_ok=True)
    options = [f"--banner={TOOLS / 'banner.html'}"] if banner else []
    subprocess.run(
        [
            str(TOOLS / "vim2html.pl"),
            *options,
            f"--canonical_prefix={CANONICAL}",
            f"--help_file={DOC / 'help.cnx'}",
            str(DOC / "tags-cn"),
            *map(str, sources()),
        ],
        cwd=output,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    for asset in ASSETS:
        shutil.copy2(TOOLS / asset, output / asset)


def build():
    BUILD.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".html-", dir=BUILD) as temp:
        output = Path(temp) / "html"
        convert(output)
        (output / MARKER).touch()
        check_pages(output)
        remove_build()
        output.rename(HTML)
    print(f"HTML built in {HTML.relative_to(ROOT)}")


def check_pages(directory):
    expected = {f"{source.stem}.html" for source in sources()} | {"tags.html"}
    actual = {path.name for path in directory.glob("*.html")}
    if actual != expected:
        raise RuntimeError(
            f"HTML files differ: missing={sorted(expected - actual)}, "
            f"extra={sorted(actual - expected)}"
        )
    for name in sorted(expected):
        page = (directory / name).read_text(encoding="utf-8")
        if "<html>" not in page or "</html>" not in page:
            raise RuntimeError(f"Incomplete HTML: {name}")
    for name in ASSETS:
        if not (directory / name).is_file():
            raise RuntimeError(f"Missing asset: {name}")


def generate_tags(directory):
    for source in sources():
        shutil.copy2(source, directory / source.name)
    env = os.environ.copy()
    env["VIMCDOC_TAG_DIR"] = str(directory)
    subprocess.run(
        [
            "vim", "-Nu", "NONE", "-n", "-i", "NONE", "-es",
            "-c", "set encoding=utf-8",
            "-c", 'execute "helptags " . fnameescape($VIMCDOC_TAG_DIR)',
            "-c", "qa!",
        ],
        env=env,
        check=True,
    )
    return directory / "tags-cn"


def tags(update=False):
    with tempfile.TemporaryDirectory(prefix="vimcdoc-tags-") as temp:
        generated = generate_tags(Path(temp))
        if update:
            shutil.copyfile(generated, DOC / "tags-cn")
            print("Updated doc/tags-cn")
        elif generated.read_bytes() != (DOC / "tags-cn").read_bytes():
            raise RuntimeError("doc/tags-cn is out of date; run make tags")
        else:
            print("Help tags match doc/tags-cn")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "check", "tags", "clean"))
    action = parser.parse_args().action
    try:
        if action == "build":
            build()
        elif action == "check":
            check_pages(HTML)
            tags()
            print("HTML checks passed")
        elif action == "tags":
            tags(update=True)
        else:
            remove_build()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
