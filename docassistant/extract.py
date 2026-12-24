"""Text extraction with the Python standard library only.

Developer: Abdalmahmoud Adil Alnoor Suliman / عبدالمحمود عادل النور سليمان
Supported: txt, md, csv, docx (zip plus XML) and text based pdf files
(FlateDecode streams with Tj and TJ operators). Scanned image PDFs and
encrypted PDFs need OCR or a password and are reported honestly.
"""
import io
import re
import zipfile
import zlib
import xml.etree.ElementTree as ET

SUPPORTED = {"txt", "md", "markdown", "csv", "docx", "pdf"}


def extension(filename):
    name = (filename or "").rsplit(".", 1)
    return name[-1].lower() if len(name) > 1 else ""


def decode_text(data):
    for enc in ("utf-8-sig", "utf-8", "cp1256", "latin-1"):
        try:
            return data.decode(enc)
        except (UnicodeDecodeError, LookupError):
            continue
    return data.decode("utf-8", errors="replace")


def extract_docx(data):
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
        xml_bytes = archive.read("word/document.xml")
    except Exception as exc:
        raise ValueError("Could not read this docx file: " + str(exc))
    root = ET.fromstring(xml_bytes)
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    paragraphs = []
    for para in root.iter(ns + "p"):
        pieces = []
        for node in para.iter():
            if node.tag == ns + "t" and node.text:
                pieces.append(node.text)
            elif node.tag == ns + "tab":
                pieces.append("\t")
            elif node.tag == ns + "br":
                pieces.append("\n")
        text = "".join(pieces).strip()
        if text:
            paragraphs.append(text)
    return "\n\n".join(paragraphs)


def _pdf_unescape(raw):
    out = bytearray()
    i = 0
    while i < len(raw):
        ch = raw[i]
        if ch == 0x5C and i + 1 < len(raw):  # backslash
            nxt = raw[i + 1]
            mapping = {ord("n"): 10, ord("r"): 13, ord("t"): 9,
                       ord("("): 40, ord(")"): 41, ord("\\"): 92}
            if nxt in mapping:
                out.append(mapping[nxt]); i += 2
            elif 48 <= nxt <= 55:
                j = i + 1
                oct_digits = b""
                while j < len(raw) and len(oct_digits) < 3 and 48 <= raw[j] <= 55:
                    oct_digits += bytes([raw[j]]); j += 1
                out.append(int(oct_digits, 8) & 0xFF); i = j
            else:
                out.append(nxt); i += 2
        else:
            out.append(ch); i += 1
    return bytes(out)


def _decode_pdf_bytes(data):
    if data.startswith(b"\xfe\xff"):
        return data[2:].decode("utf-16-be", errors="replace")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("latin-1", errors="replace")


def extract_pdf(data):
    if b"/Encrypt" in data:
        raise ValueError("This PDF is encrypted. Remove the password first, "
                         "then upload it again.")
    chunks = []
    for match in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        stream = match.group(1)
        try:
            content = zlib.decompress(stream)
        except zlib.error:
            content = stream
        # Literal strings shown with Tj, TJ, quote operators.
        for lit in re.finditer(rb"\((?:\\.|[^\\()])*\)\s*(?:Tj|'|\")", content):
            inner = lit.group(0)
            inner = inner[1:inner.rfind(b")")]
            chunks.append(_decode_pdf_bytes(_pdf_unescape(inner)))
        for arr in re.finditer(rb"\[(.*?)\]\s*TJ", content, re.S):
            pieces = []
            for lit in re.finditer(rb"\((?:\\.|[^\\()])*\)", arr.group(1)):
                pieces.append(_decode_pdf_bytes(
                    _pdf_unescape(lit.group(0)[1:-1])))
            for hexpart in re.finditer(rb"<([0-9A-Fa-f\s]+)>", arr.group(1)):
                try:
                    pieces.append(_decode_pdf_bytes(
                        bytes.fromhex(re.sub(rb"\s", b"", hexpart.group(1)).decode())))
                except Exception:
                    pass
            if pieces:
                chunks.append("".join(pieces))
        for hexpart in re.finditer(rb"<([0-9A-Fa-f\s]{4,})>\s*Tj", content):
            try:
                chunks.append(_decode_pdf_bytes(
                    bytes.fromhex(re.sub(rb"\s", b"", hexpart.group(1)).decode())))
            except Exception:
                pass
    text = "\n".join(c.strip() for c in chunks if c.strip())
    text = re.sub(r"[ \t]{2,}", " ", text)
    if len(text.strip()) < 20:
        raise ValueError(
            "No readable text layer was found in this PDF. It may be a scanned "
            "image PDF, which needs OCR. Paste the text or upload txt, md, csv "
            "or docx instead.")
    return text


def extract(filename, data):
    """Return (text, kind). Raises ValueError with an honest message."""
    if isinstance(data, str):
        data = data.encode("utf-8")
    ext = extension(filename)
    if ext in ("txt", "md", "markdown", "csv", ""):
        return decode_text(data), ext or "txt"
    if ext == "docx":
        return extract_docx(data), "docx"
    if ext == "pdf":
        return extract_pdf(data), "pdf"
    raise ValueError("Unsupported file type ." + ext +
                     ". Supported: txt, md, csv, docx and text based pdf.")
