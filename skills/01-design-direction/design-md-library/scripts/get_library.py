"""Download the DESIGN.md library into ../library from a fixed upstream commit."""
import io
import pathlib
import re
import sys
import tarfile
import urllib.request

REPO = "VoltAgent/awesome-design-md"
COMMIT = "990a5dcc995de6690a4af28ad65c2cad0b2eb475"
LIMIT = 30_000_000  # refuse anything far larger than expected
TARGET = pathlib.Path(__file__).resolve().parent.parent / "library"


def main():
    url = f"https://codeload.github.com/{REPO}/tar.gz/{COMMIT}"
    with urllib.request.urlopen(url, timeout=60) as response:
        data = response.read(LIMIT + 1)
    if len(data) > LIMIT:
        sys.exit("Download is larger than expected; nothing was written.")

    designs, readme, licence = {}, "", ""
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        for member in archive:
            if not member.isfile() or member.size > 1_000_000:
                continue
            path = member.name.split("/", 1)[-1]
            design = re.fullmatch(r"design-md/([a-z0-9][a-z0-9.-]*)/DESIGN\.md", path)
            if not design and path not in ("README.md", "LICENSE"):
                continue
            text = archive.extractfile(member).read().decode("utf-8")
            if design:
                designs[design.group(1)] = text
            elif path == "README.md":
                readme = text
            else:
                licence = text
    if len(designs) < 50:
        sys.exit("The archive does not look right; nothing was written.")

    index = ["# Library index", "", f"{len(designs)} design systems from https://github.com/{REPO}", f"Commit: {COMMIT}"]
    listed = set()
    for line in readme.splitlines():
        heading = re.match(r"### (.+)", line)
        entry = re.match(r"- \[\*\*(.+?)\*\*\]\(https://getdesign\.md/([^/]+)/design-md\) - (.+)", line)
        if heading:
            index += ["", f"## {heading.group(1)}", ""]
        elif entry and entry.group(2) in designs:
            listed.add(entry.group(2))
            index.append(f"- `{entry.group(2)}` ({entry.group(1)}): {entry.group(3)}")
    other = sorted(set(designs) - listed)
    if other:
        index += ["", "## Other", ""] + [f"- `{name}`" for name in other]

    for name, text in designs.items():
        folder = TARGET / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "DESIGN.md").write_text(text, encoding="utf-8", newline="\n")
    (TARGET / "LICENSE").write_text(licence, encoding="utf-8", newline="\n")
    (TARGET / "INDEX.md").write_text("\n".join(index) + "\n", encoding="utf-8", newline="\n")
    print(f"Saved {len(designs)} design systems to {TARGET}")


if __name__ == "__main__":
    main()
