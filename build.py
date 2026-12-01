"""Build the Keep Awake NVDA add-on package.

Usage: python build.py
Creates dist/keepAwake-<version>.nvda-addon from the addon/ folder, after turning
readme.md into addon/doc/en/readme.html (the add-on's help page in NVDA).
Uses only the Python standard library.
"""

import html
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ADDON_DIR = ROOT / "addon"
DIST_DIR = ROOT / "dist"


def _inline(text: str) -> str:
	text = html.escape(text, quote=False)
	text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
	text = re.sub(r"`(.+?)`", r"<code>\1</code>", text)
	return text


def markdownToHtml(md: str, title: str) -> str:
	"""Converts the small Markdown subset used in readme.md: headings, paragraphs, nested bullet lists."""
	out: list[str] = []
	listDepth = 0
	paragraph: list[str] = []

	def flushParagraph() -> None:
		if paragraph:
			out.append(f"<p>{_inline(' '.join(paragraph))}</p>")
			paragraph.clear()

	def closeLists(toDepth: int) -> None:
		nonlocal listDepth
		while listDepth > toDepth:
			out.append("</li></ul>")
			listDepth -= 1

	for line in md.splitlines():
		bullet = re.match(r"^( *)\* (.*)$", line)
		heading = re.match(r"^(#{1,6}) (.*)$", line)
		if bullet:
			flushParagraph()
			depth = len(bullet.group(1)) // 2 + 1
			if depth > listDepth:
				while listDepth < depth:
					out.append("<ul>")
					listDepth += 1
				out.append(f"<li>{_inline(bullet.group(2))}")
			else:
				closeLists(depth)
				out.append(f"</li><li>{_inline(bullet.group(2))}")
		elif heading:
			flushParagraph()
			closeLists(0)
			level = len(heading.group(1))
			out.append(f"<h{level}>{_inline(heading.group(2))}</h{level}>")
		elif not line.strip():
			flushParagraph()
			closeLists(0)
		else:
			closeLists(0)
			paragraph.append(line.strip())
	flushParagraph()
	closeLists(0)
	body = "\n".join(out)
	return (
		"<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
		f"<title>{html.escape(title)}</title>\n</head>\n<body>\n{body}\n</body>\n</html>\n"
	)


def readVersion() -> str:
	for line in (ADDON_DIR / "manifest.ini").read_text(encoding="utf-8").splitlines():
		key, sep, value = line.partition("=")
		if sep and key.strip() == "version":
			return value.strip().strip('"')
	raise SystemExit("version not found in manifest.ini")


def main() -> None:
	docDir = ADDON_DIR / "doc" / "en"
	docDir.mkdir(parents=True, exist_ok=True)
	(docDir / "readme.html").write_text(
		markdownToHtml((ROOT / "readme.md").read_text(encoding="utf-8"), "Keep Awake for NVDA"),
		encoding="utf-8",
	)
	DIST_DIR.mkdir(exist_ok=True)
	target = DIST_DIR / f"keepAwake-{readVersion()}.nvda-addon"
	with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
		for path in sorted(ADDON_DIR.rglob("*")):
			if path.is_dir() or "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
				continue
			zf.write(path, path.relative_to(ADDON_DIR).as_posix())
	print(f"Built {target}")


if __name__ == "__main__":
	main()
