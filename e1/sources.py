"""Source-support check, narrow scope (E1 v1.4 section 2 item 5).

Decisive copied values cite file, location and units; the harness confirms the value and
the units at that location:
  .xlsx/.xlsm  "Sheet!B7" (or "B7" for the first sheet): the cell's value (numbers within
               1e-6 relative; text case- and space-insensitive); units in that cell, in
               its column, in the cell just right of it when that cell holds no number,
               or at an optional units_location;
  .pdf         "page N": the page text (read in the container with PyMuPDF, pdftotext,
               pypdf or pdfplumber, whichever exists) holds the value and the units;
  .docx        "page N" (the document converted to PDF with LibreOffice in the container,
               when it exists), "paragraph N", "table N" or "section <heading text>":
               that page, paragraph, table or section holds the value and the units;
  .csv/.tsv    "row N" (1-based, header is row 1): a cell of that row holds the value;
               the units are in that cell, in the header of its column, or in the cell
               just right of it when that cell holds no number (a value,unit pair);
  .txt .md .json  the file text holds the value and the units.
Decisive derived values are supported only when the hard item's check passes and that
check stated the same value (1e-6 relative) and units through reproduce(name, value,
units). Any other outcome is "unsupported" (with the reason). Conclusions are recorded
with their supporting and blocking facts and stay unchecked; they never block.
"""

import asyncio
import csv
import hashlib
import io
import json
import posixpath
import re
import shlex
import zipfile
from xml.etree import ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
      "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
NUM = re.compile(r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?|[-+]?\.\d+(?:[eE][-+]?\d+)?")
DIMENSIONLESS = {"", "-", "1", "none", "dimensionless", "n/a", "ratio", "unitless"}
_SUP = str.maketrans({"²": "2", "³": "3", "⁻": "-", "¹": "1", "·": "*", "⋅": "*", "×": "x", "µ": "u", "μ": "u", "°": "deg"})

PDF_PAGE = r'''import sys
path, page = sys.argv[1], int(sys.argv[2])
if page < 1:
    sys.stderr.write("PLE_BAD_PAGE"); sys.exit(4)
def out(t):
    sys.stdout.write(t or ""); sys.exit(0)
try:
    import fitz
    d = fitz.open(path); out(d[page - 1].get_text())
except SystemExit: raise
except Exception: pass
try:
    import subprocess
    r = subprocess.run(["pdftotext", "-layout", "-f", str(page), "-l", str(page), path, "-"], capture_output=True, text=True, timeout=60)
    if r.returncode == 0: out(r.stdout)
except SystemExit: raise
except Exception: pass
for mod in ("pypdf", "PyPDF2"):
    try:
        m = __import__(mod); out(m.PdfReader(path).pages[page - 1].extract_text())
    except SystemExit: raise
    except Exception: pass
try:
    import pdfplumber
    with pdfplumber.open(path) as p: out(p.pages[page - 1].extract_text())
except SystemExit: raise
except Exception: pass
sys.stderr.write("PLE_NO_PDF_TEXT"); sys.exit(3)
'''

DOCX_TO_PDF = "mkdir -p {out} && (command -v soffice || command -v libreoffice) >/dev/null 2>&1 && " \
              "$(command -v soffice || command -v libreoffice) --headless --convert-to pdf --outdir {out} {src} >/dev/null 2>&1; " \
              "ls {out}/*.pdf 2>/dev/null | head -1"


def norm_units(u):
  return re.sub(r"\s+", "", str(u).translate(_SUP).lower())


def numbers(text):
  out = []
  for m in NUM.findall(text.translate(_SUP)):
    try:
      out.append(float(m.replace(",", "")))
    except ValueError:
      pass
  return out


def value_in(value, text):
  if isinstance(value, (int, float)):
    v = float(value)
    return any(abs(v - x) <= 1e-6 * max(abs(v), abs(x), 1e-12) for x in numbers(text))
  try:
    return value_in(float(str(value).replace(",", "")), text)
  except ValueError:
    return re.sub(r"\s+", " ", str(value).strip().lower()) in re.sub(r"\s+", " ", text.lower())


# ---------------------------------------------------------------- units (C9)
# A unit is matched as a whole unit expression: unit symbols with powers, joined by
# '/', '*', '·', '^' or (between two known unit symbols) a space. Two expressions are
# the same unit when they have the same symbols with the same powers ('kN/m' = 'kN m^-1'
# = 'kN·m⁻¹'). Symbols are case-sensitive (MN is not mN) except the imperial and
# electrical units in CASELESS. A cited unit never matches part of a larger expression:
# 'm' is not '5 m s^-1', 'kN' is not '5 kN / m'.
CASELESS = {"psf", "psi", "ksi", "ksf", "pcf", "mph", "kip", "kips", "lb", "lbs", "lbf", "ft", "in", "yd",
            "gpm", "cfm", "btu", "hp", "kva", "kvar", "kw", "kwh", "rpm", "ppm"}
_PREFIXES = ["", "y", "z", "a", "f", "p", "n", "µ", "μ", "u", "m", "c", "d", "da", "h", "k", "M", "G", "T", "P", "E"]
_PREFIXABLE = ["m", "g", "s", "A", "K", "mol", "cd", "N", "Pa", "J", "W", "C", "V", "F", "Ω", "ohm", "S", "Wb",
               "T", "H", "Hz", "L", "l", "t", "bar", "eV", "Wh", "VA", "var", "rad", "sr", "lm", "lx", "Bq", "Gy", "Sv"]
KNOWN_UNITS = {p + u for p in _PREFIXES for u in _PREFIXABLE} | {
    "h", "min", "d", "yr", "°C", "°F", "°", "%", "‰", "dB", "deg", "degC", "degF", "rev", "cycle", "cycles"}
# known symbols that are also common words: a space before them never joins a product
_NO_IMPLICIT = {"in", "a", "at", "min", "h", "d", "t", "rev"}
_SUPERSCRIPT = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")
_U_TOK = re.compile(
    r"(?P<num>[-+]?\d+(?:[.,]\d+)*)"
    r"|(?P<sup>[⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)"
    r"|(?P<word>[A-Za-z%‰°µμΩ]+(?:-[A-Za-z%‰°µμΩ]+)*)(?P<glued>\d+)?"
    r"|(?P<op>[/*^·⋅])|(?P<lp>\()|(?P<rp>\))|(?P<sp>\s+)|(?P<other>.)", re.S)


def _unit_key(word):
  w = word.replace("μ", "µ")
  return w.lower() if all(part.lower() in CASELESS for part in w.split("-")) else w


def _known(word):
  return word in KNOWN_UNITS or all(part.lower() in CASELESS or part in KNOWN_UNITS for part in word.split("-"))


def _lex(text):
  """Tokens (kind, text, space_before)."""
  out, space = [], False
  for m in _U_TOK.finditer(str(text)):
    kind = m.lastgroup
    if m.group("word") is not None:
      out.append(("word", m.group("word"), space))
      if m.group("glued"):
        out.append(("exp", m.group("glued"), False))
      space = False
    elif kind == "sp":
      space = True
    else:
      tok = m.group(kind)
      if kind == "sup":
        kind, tok = "exp", tok.translate(_SUPERSCRIPT)
      out.append((kind, tok, space))
      space = False
  return out


def _exponent(toks, i):
  """An exponent at toks[i] ('^2', '^-1', '²', glued '2', or '-1' right after a symbol):
  (power, next index), or (None, i)."""
  if i < len(toks):
    kind, tok, sp = toks[i]
    if kind == "exp":
      return int(tok), i + 1
    if kind == "num" and not sp and tok[0] in "+-" and re.fullmatch(r"[-+]\d+", tok):
      return int(tok), i + 1
    if kind == "op" and tok == "^" and i + 1 < len(toks) and toks[i + 1][0] in ("num", "exp") \
        and re.fullmatch(r"[-+]?\d+", toks[i + 1][1]):
      return int(toks[i + 1][1]), i + 2
  return None, i


def _factor(toks, i, depth=0):
  """A symbol or a parenthesized group, with its power: ({key: power}, next index, ok)."""
  if i >= len(toks):
    return None, i, False
  kind, tok, _ = toks[i]
  if kind == "word":
    p, j = _exponent(toks, i + 1)
    return {_unit_key(tok): p if p is not None else 1}, j, True
  if kind == "lp" and depth < 3:
    inner, j, ok = _expr(toks, i + 1, depth + 1)
    if not ok or j >= len(toks) or toks[j][0] != "rp":
      return None, j, False
    p, j = _exponent(toks, j + 1)
    if p is not None:
      inner = {k: v * p for k, v in inner.items()}
    return inner, j, True
  return None, i, False


def _merge(acc, f, sign):
  for k, v in f.items():
    acc[k] = acc.get(k, 0) + sign * v


def _reciprocal(toks, i):
  """'1/' at toks[i] (a reciprocal unit such as 1/s)."""
  return (i + 1 < len(toks) and toks[i][0] == "num" and toks[i][1] == "1" and toks[i + 1][0] == "op"
          and toks[i + 1][1] == "/" and not toks[i + 1][2])


def _expr(toks, i, depth=0):
  """A maximal unit expression starting at toks[i] (a symbol, a group or '1/'):
  ({key: power}, next index, ok)."""
  acc = {}
  if _reciprocal(toks, i):
    f, j, ok = _factor(toks, i + 2, depth)
    if not ok:
      return None, j, False
    _merge(acc, f, -1)
    last_word = toks[i + 2][1] if toks[i + 2][0] == "word" else None
  else:
    f, j, ok = _factor(toks, i, depth)
    if not ok:
      return None, j, False
    _merge(acc, f, 1)
    last_word = toks[i][1] if toks[i][0] == "word" else None
  while j < len(toks):
    kind, tok, sp = toks[j]
    if kind == "op" and tok in "/*·⋅":
      f, k, ok = _factor(toks, j + 1, depth)
      if not ok:
        return None, k, False  # an operator with nothing after it: not a unit expression
      _merge(acc, f, -1 if tok == "/" else 1)
      last_word = toks[j + 1][1] if toks[j + 1][0] == "word" else None
      j = k
    elif kind == "op":  # '^' not followed by a power
      return None, j, False
    elif kind == "word" and sp and last_word is not None and _known(last_word) and _known(tok):
      p, k = _exponent(toks, j + 1)
      if tok in _NO_IMPLICIT and p is None:
        break
      _merge(acc, {_unit_key(tok): p if p is not None else 1}, 1)
      last_word, j = tok, k
    else:
      break
  return acc, j, True


def _canon(acc):
  return frozenset((k, v) for k, v in acc.items() if v != 0)


def unit_expressions(text):
  """Every whole unit expression in a text, as a set of (symbol, power) sets. An
  expression right after an operator or right before one is part of something larger
  (a number divided by a unit, a unit divided by a number) and is left out."""
  toks, out, i = _lex(text), set(), 0
  while i < len(toks):
    kind = toks[i][0]
    if kind not in ("word", "lp") and not _reciprocal(toks, i):
      i += 1
      continue
    acc, j, ok = _expr(toks, i)
    if not ok and kind == "lp":  # not a unit group, e.g. '(kN, max)': look inside it
      i += 1
      continue
    prev = toks[i - 1] if i > 0 else None
    nxt = toks[j] if ok and j < len(toks) else None
    after = toks[j + 1] if ok and j + 1 < len(toks) else None
    inside_group = (prev and prev[0] == "lp" and nxt and nxt[0] == "rp"
                    and after is not None and (after[0] in ("op", "exp") or (after[0] == "num" and not after[2])))
    if ok and not (prev and prev[0] == "op") and not (nxt and nxt[0] in ("op", "exp")) and not inside_group:
      out.add(_canon(acc))
    i = max(j, i + 1)
  return out


def canon_units(units):
  """The (symbol, power) set of a cited unit, or None when it is not one whole unit
  expression."""
  toks = _lex(units)
  if not toks or (toks[0][0] not in ("word", "lp") and not _reciprocal(toks, 0)):
    return None
  acc, j, ok = _expr(toks, 0)
  return _canon(acc) if ok and j == len(toks) else None


def same_units(a, b):
  if norm_units(a) in DIMENSIONLESS and norm_units(b) in DIMENSIONLESS:
    return True
  ca, cb = canon_units(a), canon_units(b)
  if ca is None or cb is None:
    return re.sub(r"\s+", "", str(a)) == re.sub(r"\s+", "", str(b))
  return ca == cb


def units_in(units, text):
  """The cited units appear in the text as a whole unit expression (see above)."""
  if norm_units(units) in DIMENSIONLESS:
    return True
  c = canon_units(units)
  return c is not None and c in unit_expressions(text)


# ---------------------------------------------------------------- xlsx
def _col(ref):
  m = re.match(r"^\$?([A-Za-z]{1,3})\$?(\d{1,7})$", ref)
  if not m:
    return None
  col = 0
  for ch in m.group(1).upper():
    col = col * 26 + ord(ch) - 64
  return col, int(m.group(2))


def xlsx_cells(data, sheet):
  """{(col, row): text} of one sheet (cached values for formulas)."""
  z = zipfile.ZipFile(io.BytesIO(data))
  wb = ET.fromstring(z.read("xl/workbook.xml"))
  rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
  targets = {r.get("Id"): r.get("Target") for r in rels.findall("pr:Relationship", NS)}
  sheets = [(s.get("name"), targets.get(s.get("{%s}id" % NS["r"]))) for s in wb.find("m:sheets", NS)]
  if not sheets:
    raise KeyError("no sheets")
  if sheet is None:
    target = sheets[0][1]
  else:
    match = [t for n, t in sheets if n == sheet] or [t for n, t in sheets if n.lower() == sheet.lower()]
    if not match:
      raise KeyError(f"no sheet {sheet!r}")
    target = match[0]
  target = target.lstrip("/")
  target = target if target.startswith("xl/") else posixpath.normpath("xl/" + target)
  shared = []
  if "xl/sharedStrings.xml" in z.namelist():
    for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
      shared.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
  cells = {}
  for c in ET.fromstring(z.read(target)).iter("{%s}c" % NS["m"]):
    pos = _col(c.get("r") or "")
    if pos is None:
      continue
    t, v = c.get("t"), c.find("m:v", NS)
    if t == "s" and v is not None:
      text = shared[int(v.text)] if v.text and v.text.isdigit() and int(v.text) < len(shared) else ""
    elif t == "inlineStr":
      text = "".join(x.text or "" for x in c.iter("{%s}t" % NS["m"]))
    else:
      text = v.text if v is not None and v.text is not None else ""
    cells[pos] = text
  return cells


def split_cell_location(loc):
  loc = loc.strip()
  if "!" in loc:
    sheet, ref = loc.rsplit("!", 1)
    return sheet.strip().strip("'"), ref.strip()
  return None, loc


# ---------------------------------------------------------------- confirmation
def resolve(path, workdir):
  p = path if path.startswith("/") else posixpath.join(workdir or "/", path)
  return posixpath.normpath(p)


def _page(loc):
  """1-based page number, or None (page 0 does not exist)."""
  m = re.search(r"(?:page|p\.?)\s*(\d+)", loc, re.I) or re.match(r"^\s*(\d+)\s*$", loc)
  n = int(m.group(1)) if m else None
  return n if n is not None and n >= 1 else None


async def _page_text(session, path, page, clk):
  """(text, None) or (None, reason): one PDF page's text, read in the container. Staging
  and the exec share one deadline that ends by T1 and stays within the exec cap."""
  from .checkpoints import Deadline  # local import: avoids a cycle
  t = clk.timeout(min(60, clk.exec_cap))
  if t is None:
    return None, "no time left to read the page"
  dl = Deadline(t)
  await dl.call(session.write_file("/tmp/ple_checks/pdf_page.py", PDF_PAGE))
  r = await dl.call(session.exec(f"python3 /tmp/ple_checks/pdf_page.py {shlex.quote(path)} {page}",
                                 timeout_sec=dl.exec_timeout()))
  if r.get("exit_code") != 0:
    out = r.get("output", "")
    return None, "could not read the page text" + (" (no PDF text tool in the container)" if "PLE_NO_PDF_TEXT" in out else "")
  return r.get("output", ""), None


async def confirm_copied(session, rec, clk):
  """(status, reason) for a decisive copied value."""
  path = resolve(rec["file"], session.workdir)
  ext = posixpath.splitext(path)[1].lower()
  try:
    if ext == ".pdf":
      page = _page(rec["location"])
      if page is None:
        return "unsupported", "PDF location must name a page, numbered from 1 (e.g. 'page 4')"
      text, why = await _page_text(session, path, page, clk)
      if text is None:
        return "unsupported", why
      cell_texts = [text]
    else:
      t = clk.timeout(min(60, clk.exec_cap))
      if t is None:
        return "unsupported", "no time left to read the source"
      data = await asyncio.wait_for(session.read_file(path), t)
      if ext in (".xlsx", ".xlsm"):
        sheet, ref = split_cell_location(rec["location"])
        pos = _col(ref)
        if pos is None:
          return "unsupported", "spreadsheet location must be a cell such as 'Sheet1!B7'"
        cells = xlsx_cells(data, sheet)
        text = cells.get(pos, "")
        if not value_in(rec["value"], text):
          return "unsupported", f"cell {rec['location']} holds {text[:60]!r}, not {rec['value']!r}"
        ul = rec.get("units_location")
        if ul:
          s2, r2 = split_cell_location(ul)
          p2 = _col(r2)
          utexts = [xlsx_cells(data, s2 or sheet).get(p2, "")] if p2 else []
        else:
          # units in the cell, its column, or the cell just right of it when that cell holds
          # no number (a value,unit pair); never another quantity's units elsewhere in the row
          right = cells.get((pos[0] + 1, pos[1]), "")
          utexts = [text] + [v for (c, r_), v in cells.items() if c == pos[0]]
          if right and not numbers(str(right)):
            utexts.append(right)
        if any(units_in(rec["units"], u) for u in utexts):
          return "supported", "cell value and units confirmed"
        return "unsupported", f"units {rec['units']!r} not found in the cell, its row or its column"
      if ext in (".docx", ".docm"):
        text, why = await docx_location_text(session, path, data, rec["location"], clk)
        if text is None:
          return "unsupported", why
      elif ext in (".csv", ".tsv"):
        # records, not lines: a quoted field may span lines
        records = list(csv.reader(io.StringIO(data.decode("utf-8-sig", "replace")),
                                  delimiter="\t" if ext == ".tsv" else ","))
        m = re.search(r"row\s*(\d+)", rec["location"], re.I)
        if not m or not 1 <= int(m.group(1)) <= len(records):
          return "unsupported", f"CSV location must be a row from 1 to {len(records)} ('row 3'; the header is row 1)"
        row = records[int(m.group(1)) - 1]
        header = records[0] if records else []
        cols = [c for c, cell in enumerate(row) if value_in(rec["value"], cell)]
        if not cols:
          return "unsupported", f"value {rec['value']!r} not found in {rec['location']}"
        # the units belong to the value's own column: its cell, its header, or the cell just
        # right of it when that cell holds no number (a value,unit pair); never another
        # column's header or another quantity's units elsewhere in the row
        for c in cols:
          own = [row[c], header[c] if c < len(header) else ""]
          if c + 1 < len(row) and not numbers(row[c + 1]):
            own.append(row[c + 1])
          if any(units_in(rec["units"], u) for u in own):
            return "supported", "row value and units confirmed (its cell, its column header or the units cell next to it)"
        return "unsupported", (f"units {rec['units']!r} not found with the value: in its cell, its column header "
                               "or the units-only cell just right of it")
      elif ext in (".txt", ".md", ".json"):
        text = data.decode("utf-8", "replace")
      else:
        return "unsupported", f"no source-support reader for {ext or 'this file type'}"
      cell_texts = [text]
    text = "\n".join(cell_texts)
    if not value_in(rec["value"], text):
      return "unsupported", f"value {rec['value']!r} not found at {rec['location']}"
    if not units_in(rec["units"], text):
      return "unsupported", f"units {rec['units']!r} not found at {rec['location']}"
    return "supported", "value and units confirmed"
  except Exception as exc:  # pylint: disable=broad-exception-caught
    return "unsupported", f"could not read the source: {type(exc).__name__}: {str(exc)[:150]}"


def _docx_blocks(data):
  """Paragraph texts (in order, with heading flags) and table texts of a Word file."""
  root = ET.fromstring(zipfile.ZipFile(io.BytesIO(data)).read("word/document.xml"))
  body = root.find("w:body", NS)
  paras, tables = [], []
  w = "{%s}" % NS["w"]
  for el in body:
    if el.tag == w + "p":
      style = el.find(f"{w}pPr/{w}pStyle")
      heading = style is not None and "heading" in (style.get(w + "val") or "").lower()
      paras.append(("".join(t.text or "" for t in el.iter(w + "t")), heading))
    elif el.tag == w + "tbl":
      tables.append(" | ".join("".join(t.text or "" for t in c.iter(w + "t")) for c in el.iter(w + "tc")))
  return paras, tables


async def docx_location_text(session, path, data, loc, clk):
  """Text at a Word location, or (None, reason)."""
  m = re.search(r"(page|paragraph|para|table)\s*(\d+)", loc, re.I)
  if m and int(m.group(2)) < 1:
    return None, "pages, paragraphs and tables are numbered from 1"
  if m and m.group(1).lower() == "page":
    t = clk.timeout(min(150, clk.exec_cap))
    if t is None:
      return None, "no time left to read the page"
    out = f"/tmp/ple_checks/docx_{hashlib.sha256(path.encode()).hexdigest()[:12]}"
    r = await asyncio.wait_for(session.exec(DOCX_TO_PDF.format(out=shlex.quote(out), src=shlex.quote(path)),
                                            timeout_sec=max(1, t - 2)), t)
    pdf = (r.get("output") or "").strip().splitlines()
    if not pdf:
      return None, "Word page text needs LibreOffice, which this container lacks; cite 'paragraph N', 'table N' or 'section <heading>'"
    text, why = await _page_text(session, pdf[0], int(m.group(2)), clk)
    return (text, "") if text is not None else (None, why)
  paras, tables = _docx_blocks(data)
  if m and m.group(1).lower() in ("paragraph", "para"):
    n = int(m.group(2))
    return (paras[n - 1][0], "") if 1 <= n <= len(paras) else (None, f"the document has {len(paras)} paragraphs")
  if m and m.group(1).lower() == "table":
    n = int(m.group(2))
    return (tables[n - 1], "") if 1 <= n <= len(tables) else (None, f"the document has {len(tables)} tables")
  m = re.search(r"section\s+(.+)", loc, re.I)
  if m:
    want = re.sub(r"\s+", " ", m.group(1).strip().strip("'\"").lower())
    for i, (text, heading) in enumerate(paras):
      if heading and want in re.sub(r"\s+", " ", text.lower()):
        block = [text]
        for t2, h2 in paras[i + 1:]:
          if h2:
            break
          block.append(t2)
        return "\n".join(block), ""
    return None, f"no heading containing {m.group(1)!r}"
  return None, "Word location must be 'page N', 'paragraph N', 'table N' or 'section <heading>'"


def derived_status(rec, check_view, check_values):
  st = check_view.get(rec["check"], "unchecked")
  if st != "passed":
    return "unsupported", f"its check {rec['check']} is {st}"
  for v in check_values.get(rec["check"], []):
    if v.get("name") != rec["name"]:
      continue
    try:
      same = value_in(float(v.get("value")), repr(float(rec["value"])))
    except (TypeError, ValueError):
      same = str(v.get("value")).strip().lower() == str(rec["value"]).strip().lower()
    if same and same_units(v.get("units", ""), rec["units"]):
      return "supported", "reproduced by a passing check"
    return "unsupported", f"check {rec['check']} reproduced {v.get('value')!r} {v.get('units', '')}, not {rec['value']!r} {rec['units']}"
  return "unsupported", f"check {rec['check']} passes but never states {rec['name']} with reproduce(name, value, units)"


class Confirmer:
  """Confirms each copied value once per citation (inputs do not change during a run)."""

  def __init__(self):
    self.cache = {}

  async def statuses(self, session, checklist, check_view, check_values, clk):
    out = {}
    for name, rec in checklist.values.items():
      if rec["kind"] == "derived":
        out[name] = derived_status(rec, check_view, check_values)
        continue
      key = json.dumps(rec, sort_keys=True, default=str)
      if key not in self.cache:
        self.cache[key] = await confirm_copied(session, rec, clk)
      out[name] = self.cache[key]
    return out
