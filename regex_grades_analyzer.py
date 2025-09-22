import re, sys, pandas as pd
from pathlib import Path
from PyPDF2 import PdfReader

# patterns
CODE_PAT = (
    r'(?:B\s*U\s*C\s*I|C\s*O\s*I\s*Y|S\s*S\s*C\s*S)'
    r'[A-Z0-9\s]*?[HS]?\s*[4-6]\b'
)
CODE = re.compile(CODE_PAT, re.I)
CRED = re.compile(r'\b(15|30)\b')
MARK = re.compile(r'\b([4-9]\d|100|4\s*U)\b', re.I)  # 40–100 or “4U”
BAD  = {"AAA","ANA","BBB","BCB","HCH","III"}         # junk tokens to drop

def tidy(tok: str) -> str:
    """Collapse inner spaces → BUCI030H5 / BUCI027S6."""
    return re.sub(r'\s+', '', tok.upper())

def level_from_code(tok: str) -> int | None:
    t = tidy(tok)
    return int(t[-1]) if t and t[-1] in "456" else None

def clean_mark(tok: str) -> int:
    """Digits inside token → int mark (e.g. '4U'→40, '76P'→76)."""
    return int(re.sub(r'\D', '', tok)) if tok else 40

def extract_mark(tail: str) -> int:
    """
    Reassesment logic when grade is capped to passmark (40):
    'F', 'Fr', or isolated '0' -> treat as a pass-at-40.
    Fallback default is 40.
    """
    m = MARK.search(tail)
    if m:
        return clean_mark(m.group(0))
    if re.search(r'\b0\b', tail) or re.search(r'\bF(R)?\b', tail, re.I):
        return 40
    return 40

def normalize_module_name(raw: str) -> str:
    s = raw

    # remove leading 'aaa' that is glued to the first word (Aaacomputer -> Computer)
    s = re.sub(r'^\s*[Aa]{3}(?=[A-Za-z])', '', s)

    # remove any stand-alone junk 'AAA' etc that slipped into the middle
    s = re.sub(r'\b(?:AAA|ANA|BBB|BCB|HCH)\b', '', s, flags=re.I)

    # strip trailing Roman-numeral part number or OCR lookalikes: ' I', ' II', ' III', ' l', ' li', ' lii', '1', '11', '111'
    s = re.sub(r'[\s\-]*(?:[Ii\|l]{1,3}|1{1,3})\s*$', '', s)

    # tidy spaces and case
    s = re.sub(r'\s+', ' ', s).strip()
    return s.title()

# PDF -> lines (first page)
def pdf_lines(path: str):
    txt = "\n".join(p.extract_text() or "" for p in PdfReader(path).pages[:1])
    return [ln.strip() for ln in txt.splitlines() if ln.strip()]

# group lines by module (code … up-to‐next code)
def module_blocks(lines):
    block = []
    for ln in lines + ["END"]:                 # sentinel
        if CODE.search(ln) and block:
            yield " ".join(block)
            block = []
        block.append(ln)

# parse to DataFrame
def parse(lines):
    rows = []
    for blk in module_blocks(lines):
        code_m, cred_m = CODE.search(blk), CRED.search(blk)
        if not (code_m and cred_m):
            continue

        code_raw = code_m.group(0)
        code  = tidy(code_raw)
        level = level_from_code(code_raw)
        if level not in (5, 6):                # keep only L5 / L6
            continue

        credits = int(cred_m.group(1))

        # mark = first 40–100 AFTER credits (skip attempt digit like " 1 " / " 2 ")
        tail = blk.split(cred_m.group(1), 1)[1]
        tail = re.sub(r'^\s*\d\s*', '', tail, 1)   # drop “attempt 1/2”
        mark = extract_mark(tail)

        # module name = block minus code / credit / mark / attempt number
        tmp = blk
        for pat in (code_raw, cred_m.group(1), MARK.search(tail).group(0) if MARK.search(tail) else "", r'\b\d\b'):
            tmp = re.sub(pat, '', tmp, 1)

        # collapse tokens, remove table junk, then normalize
        name_tokens = [t for t in tmp.split() if t.upper() not in BAD]
        name = normalize_module_name(" ".join(name_tokens))

        rows.append(dict(module=name, code=code, level=level, credits=credits, mark=mark))
    
    return pd.DataFrame(rows)

# Common Award Scheme Classifier --> https://www.bbk.ac.uk/documents/common-award-scheme-regulations-24-25.pdf
def classify(df):
    if df.empty:
        return None, "no rows extracted"

    # keep only L5/L6 rows
    df = df[df["level"].isin([5, 6])].copy()
    if df.empty:
        return None, "no L5/L6 rows"

    credit_w_map = {15: 0.5, 30: 1.0, 60: 2.0}
    level_w_map  = {5: 0.5, 6: 1.0}

    df["credit_w"] = df["credits"].map(credit_w_map).fillna(0.0)
    df["level_w"]  = df["level"].map(level_w_map).fillna(0.0)
    df["mod_w"]    = df["credit_w"] * df["level_w"]
    df["wmm"]      = df["mod_w"] * df["mark"]

    tot_w = df["mod_w"].sum()
    if tot_w == 0:
        return None, "sum of weights is zero"

    final = round(df["wmm"].sum() / tot_w, 2)

    cls = ("First-Class Honours"        if final >= 70 else
           "Upper Second-Class Honours (2:1)" if final >= 60 else
           "Lower Second-Class Honours (2:2)" if final >= 50 else
           "Third-Class Honours"        if final >= 40 else "Fail")

    return final, cls

# main
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("\n")
        print("THIS IS A PDF/REGEX BIRKBECK-ONLY DEGREE CLASSIFICATION PREDICTOR/CALCULATOR")
        print("\nOpen your grades at bbk.ac.uk > (Login) > My records > My studies > (Expand) > Print > Save as PDF, Portrait, with custom scale ~52% (to fit on single page).")
        print("Make sure that yor PDF file saved to same folder as this regex_grades_analyzer.py file: For example, both on Desktop.")
        print("In case of REASSESMENT scenario (missing grade, 0, FR) algorithm will put 40% (40/100) as a capped pass mark.")
        print("In case of issues with path or/and enviromental variables, see command/s that usually helps below:")
        print('''>>> cd "$Env:USERPROFILE\OneDrive\Desktop" or cd "$Env:USERPROFILE\Desktop"''')
        print( "\n--> Usage:"'\033[1m'+" python regex_grades_analyzer.py YOUR_FILE_NAME.pdf"'\033[0m') # bold usage command
        print("\n")
        sys.exit(1)

    infile = Path(sys.argv[1])
    if not infile.exists():
        sys.exit("file not found")

    df = parse(pdf_lines(str(infile)))

    # pretty print
    print("Extracted modules")
    if not df.empty:
        print(df.loc[:, ["module", "level", "credits", "mark"]].to_string(index=False))
    else:
        print(df)

    pct, cls = classify(df)
    print("\nFinal result")
    if pct is None:
        print("Error:", cls)
    else:
        print(f"Final percentage: {pct:.2f} %")
        print(f"Degree classification: {cls}")

        print("\n")
