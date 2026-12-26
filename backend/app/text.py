"""Convert between the plain text React uses and the HTML Frappe stores."""

from html import escape, unescape
from html.parser import HTMLParser


def to_html(text: str) -> str:
    return escape(text, quote=False).replace("\r\n", "\n").replace("\n", "<br>")


class _TextReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        if tag == "br":
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("p", "div", "li"):
            self.parts.append("\n")


def to_text(html: str | None) -> str:
    reader = _TextReader()
    reader.feed(html or "")
    reader.close()
    return "".join(reader.parts).strip()


def unescape_text(text: str | None) -> str:
    return unescape(text or "")
