#!/usr/bin/env python3
"""
Software Metrics Collection Script
Digital Exam Management System
Collects LOC, Halstead, and cyclomatic complexity metrics from actual source files.
"""

import os
import re
import json
import math
from pathlib import Path
from collections import defaultdict

# ─────────────────────────────────────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────────────────────────────────────

BASE_DIR = Path(r"c:\Users\mridu\web development\project_SE")
BACKEND_SRC = BASE_DIR / "backend" / "src" / "main" / "java"
FRONTEND_SRC = BASE_DIR / "frontend" / "src"

EXCLUDED_DIRS = {"node_modules", "target", "build", "dist", ".git", "bin"}

# ─────────────────────────────────────────────────────────────────────────────
# File Collection
# ─────────────────────────────────────────────────────────────────────────────

def collect_files(root, extensions):
    """Collect all files with given extensions, excluding excluded dirs."""
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDED_DIRS]
        for fname in filenames:
            if any(fname.endswith(ext) for ext in extensions):
                files.append(Path(dirpath) / fname)
    return sorted(files)

java_files = collect_files(BACKEND_SRC, [".java"])
js_files = collect_files(FRONTEND_SRC, [".js", ".jsx"])
css_files = collect_files(FRONTEND_SRC, [".css"])
all_frontend = js_files + css_files

print(f"Java files found: {len(java_files)}")
print(f"JS/JSX files found: {len(js_files)}")
print(f"CSS files found: {len(css_files)}")

# ─────────────────────────────────────────────────────────────────────────────
# LOC Counting
# ─────────────────────────────────────────────────────────────────────────────

def count_loc_java(path):
    """Count LOC for Java files: total, blank, comment, code."""
    total = blank = comment = code = 0
    in_block_comment = False
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            total += 1
            stripped = line.strip()
            if not stripped:
                blank += 1
                continue
            if in_block_comment:
                comment += 1
                if "*/" in stripped:
                    in_block_comment = False
                continue
            if stripped.startswith("/*") or stripped.startswith("/**"):
                comment += 1
                if "*/" not in stripped[2:]:
                    in_block_comment = True
                continue
            if stripped.startswith("//") or stripped.startswith("*"):
                comment += 1
                continue
            code += 1
    return {"total": total, "blank": blank, "comment": comment, "code": code}

def count_loc_js(path):
    """Count LOC for JS/JSX files."""
    total = blank = comment = code = 0
    in_block_comment = False
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            total += 1
            stripped = line.strip()
            if not stripped:
                blank += 1
                continue
            if in_block_comment:
                comment += 1
                if "*/" in stripped:
                    in_block_comment = False
                continue
            if stripped.startswith("/*"):
                comment += 1
                if "*/" not in stripped[2:]:
                    in_block_comment = True
                continue
            if stripped.startswith("//") or stripped.startswith("*"):
                comment += 1
                continue
            code += 1
    return {"total": total, "blank": blank, "comment": comment, "code": code}

def count_loc_css(path):
    """Count LOC for CSS files."""
    total = blank = comment = code = 0
    in_block_comment = False
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            total += 1
            stripped = line.strip()
            if not stripped:
                blank += 1
                continue
            if in_block_comment:
                comment += 1
                if "*/" in stripped:
                    in_block_comment = False
                continue
            if stripped.startswith("/*"):
                comment += 1
                if "*/" not in stripped[2:]:
                    in_block_comment = True
                continue
            code += 1
    return {"total": total, "blank": blank, "comment": comment, "code": code}

# Compute LOC per file
java_loc_data = {}
for f in java_files:
    java_loc_data[str(f)] = count_loc_java(f)

js_loc_data = {}
for f in js_files:
    js_loc_data[str(f)] = count_loc_js(f)

css_loc_data = {}
for f in css_files:
    css_loc_data[str(f)] = count_loc_css(f)

def sum_loc(data):
    total = blank = comment = code = 0
    for v in data.values():
        total += v["total"]
        blank += v["blank"]
        comment += v["comment"]
        code += v["code"]
    return {"total": total, "blank": blank, "comment": comment, "code": code}

java_loc_total = sum_loc(java_loc_data)
js_loc_total = sum_loc(js_loc_data)
css_loc_total = sum_loc(css_loc_data)

frontend_loc_total = {
    "total": js_loc_total["total"] + css_loc_total["total"],
    "blank": js_loc_total["blank"] + css_loc_total["blank"],
    "comment": js_loc_total["comment"] + css_loc_total["comment"],
    "code": js_loc_total["code"] + css_loc_total["code"],
}

overall_loc = {
    "total": java_loc_total["total"] + frontend_loc_total["total"],
    "blank": java_loc_total["blank"] + frontend_loc_total["blank"],
    "comment": java_loc_total["comment"] + frontend_loc_total["comment"],
    "code": java_loc_total["code"] + frontend_loc_total["code"],
}

print("\n=== LOC Summary ===")
print(f"Java: {java_loc_total}")
print(f"JS/JSX: {js_loc_total}")
print(f"CSS: {css_loc_total}")
print(f"Frontend Total: {frontend_loc_total}")
print(f"Overall: {overall_loc}")

# Per-file LOC table for Java
print("\n=== Java LOC Per File ===")
for f, d in java_loc_data.items():
    rel = Path(f).relative_to(BACKEND_SRC)
    print(f"  {rel}: total={d['total']}, code={d['code']}, comment={d['comment']}, blank={d['blank']}")

print("\n=== Frontend LOC Per File ===")
for f, d in {**js_loc_data, **css_loc_data}.items():
    rel = Path(f).relative_to(FRONTEND_SRC)
    print(f"  {rel}: total={d['total']}, code={d['code']}, comment={d['comment']}, blank={d['blank']}")

# ─────────────────────────────────────────────────────────────────────────────
# Halstead Metrics (Java)
# ─────────────────────────────────────────────────────────────────────────────

# Java operators (keywords + punctuation operators)
JAVA_OPERATORS = {
    # Keywords used as operators/control
    "if", "else", "for", "while", "do", "switch", "case", "break", "continue",
    "return", "throw", "try", "catch", "finally", "new", "instanceof",
    "class", "interface", "extends", "implements", "import", "package",
    "public", "private", "protected", "static", "final", "abstract",
    "synchronized", "volatile", "transient", "native", "strictfp",
    "void", "boolean", "int", "long", "double", "float", "char", "byte", "short",
    # Symbolic operators
    "=", "==", "!=", "<", ">", "<=", ">=", "&&", "||", "!", "+", "-", "*", "/",
    "%", "++", "--", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "~",
    "&", "|", "^", "<<", ">>", ">>>", "<<=", ">>=", ">>>=", "?", ":",
    ".", ",", ";", "(", ")", "{", "}", "[", "]", "@", "::", "->"
}

JAVA_KEYWORDS_AS_OPS = {
    "if", "else", "for", "while", "do", "switch", "case", "break", "continue",
    "return", "throw", "try", "catch", "finally", "new", "instanceof",
    "class", "interface", "extends", "implements", "import", "package",
    "public", "private", "protected", "static", "final", "abstract",
    "synchronized", "void", "boolean", "int", "long", "double", "float",
    "char", "byte", "short"
}

JAVA_SYMBOLIC_OPS = {
    "=", "==", "!=", "<", ">", "<=", ">=", "&&", "||", "!", "+", "-", "*", "/",
    "%", "++", "--", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "~",
    "&", "|", "^", "<<", ">>", ">>>", "<<=", ">>=", ">>>=", "?", ":",
    ".", ",", ";", "(", ")", "{", "}", "[", "]", "@", "::", "->"
}

def tokenize_java(source):
    """
    Tokenize Java source into (type, value) tuples.
    type: 'op' or 'operand'
    Strips comments and string literals (they become operands).
    """
    # Remove block comments
    source = re.sub(r'/\*.*?\*/', ' ', source, flags=re.DOTALL)
    # Remove line comments
    source = re.sub(r'//[^\n]*', ' ', source)
    
    operators = []
    operands = []
    
    # Extract string literals as operands
    for m in re.finditer(r'"(?:[^"\\]|\\.)*"', source):
        operands.append(("string_literal", m.group()))
    source = re.sub(r'"(?:[^"\\]|\\.)*"', ' __STR__ ', source)
    
    # Extract char literals
    for m in re.finditer(r"'(?:[^'\\]|\\.)'", source):
        operands.append(("char_literal", m.group()))
    source = re.sub(r"'(?:[^'\\]|\\.)'", ' __CHR__ ', source)
    
    # Tokenize: symbolic operators (multi-char first), identifiers, numbers
    token_pattern = re.compile(
        r'(>>>=|<<=|>>=|===|!==|>>>|<<=|>>=|&&|\|\||==|!=|<=|>=|\+\+|--|'
        r'\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<|>>|::|->|'
        r'[+\-*/%&|^~!<>=?:.,;(){}\[\]@]|'
        r'[A-Za-z_$][A-Za-z0-9_$]*|'
        r'\d+(?:\.\d+)?(?:[eE][+-]?\d+)?[fFdDlL]?|'
        r'__STR__|__CHR__)'
    )
    
    for m in token_pattern.finditer(source):
        tok = m.group()
        if tok in JAVA_KEYWORDS_AS_OPS or tok in JAVA_SYMBOLIC_OPS:
            operators.append(tok)
        elif tok in ("__STR__", "__CHR__"):
            operands.append(tok)
        else:
            # identifier or number
            operands.append(tok)
    
    return operators, operands

def halstead_metrics(operators_list, operands_list):
    """Calculate Halstead metrics from operator and operand lists."""
    from collections import Counter
    op_counts = Counter(operators_list)
    opd_counts = Counter(operands_list)
    
    n1 = len(op_counts)         # distinct operators
    n2 = len(opd_counts)        # distinct operands
    N1 = sum(op_counts.values()) # total operators
    N2 = sum(opd_counts.values()) # total operands
    
    n = n1 + n2
    N = N1 + N2
    
    if n > 0:
        V = N * math.log2(n) if n > 1 else 0
    else:
        V = 0
    
    D = (n1 / 2) * (N2 / n2) if n2 > 0 else 0
    E = D * V
    T = E / 18  # seconds
    B = V / 3000
    
    return {
        "n1": n1, "n2": n2, "N1": N1, "N2": N2,
        "n": n, "N": N,
        "V": round(V, 2),
        "D": round(D, 2),
        "E": round(E, 2),
        "T_seconds": round(T, 2),
        "T_hours": round(T / 3600, 4),
        "B": round(B, 4),
        "top_operators": dict(op_counts.most_common(10)),
        "top_operands": dict(opd_counts.most_common(10)),
    }

# Aggregate Java Halstead
all_java_operators = []
all_java_operands = []
java_halstead_per_file = {}

for f in java_files:
    with open(f, encoding="utf-8", errors="replace") as fh:
        src = fh.read()
    ops, opds = tokenize_java(src)
    all_java_operators.extend(ops)
    all_java_operands.extend(opds)
    rel = str(Path(f).relative_to(BACKEND_SRC))
    java_halstead_per_file[rel] = halstead_metrics(ops, opds)

java_halstead = halstead_metrics(all_java_operators, all_java_operands)
print("\n=== Java Halstead Metrics ===")
for k, v in java_halstead.items():
    if k not in ("top_operators", "top_operands"):
        print(f"  {k}: {v}")
print(f"  Top operators: {java_halstead['top_operators']}")

# ─────────────────────────────────────────────────────────────────────────────
# Halstead Metrics (JavaScript/JSX)
# ─────────────────────────────────────────────────────────────────────────────

JS_KEYWORDS_AS_OPS = {
    "if", "else", "for", "while", "do", "switch", "case", "break", "continue",
    "return", "throw", "try", "catch", "finally", "new", "delete", "typeof",
    "instanceof", "in", "of", "void", "import", "export", "default", "class",
    "extends", "super", "const", "let", "var", "function", "async", "await",
    "yield", "static", "get", "set", "from", "as"
}

JS_SYMBOLIC_OPS = {
    "=", "==", "===", "!=", "!==", "<", ">", "<=", ">=", "&&", "||", "??",
    "!", "+", "-", "*", "**", "/", "%", "++", "--", "+=", "-=", "*=", "/=",
    "%=", "**=", "&=", "|=", "^=", "~", "&", "|", "^", "<<", ">>", ">>>",
    "<<=", ">>=", ">>>=", "?", ":", ".", ",", ";", "(", ")", "{", "}", "[",
    "]", "=>", "?.","...", "??"
}

def tokenize_js(source):
    """Tokenize JS/JSX source into operators and operands."""
    # Remove block comments
    source = re.sub(r'/\*.*?\*/', ' ', source, flags=re.DOTALL)
    # Remove line comments
    source = re.sub(r'//[^\n]*', ' ', source)
    # Remove JSX-style comments {/* */}
    source = re.sub(r'\{/\*.*?\*/\}', ' ', source, flags=re.DOTALL)
    
    # Extract template literals as operands
    source = re.sub(r'`[^`]*`', ' __TMPL__ ', source, flags=re.DOTALL)
    # Extract string literals
    source = re.sub(r'"(?:[^"\\]|\\.)*"', ' __STR__ ', source)
    source = re.sub(r"'(?:[^'\\]|\\.)*'", " __STR__ ", source)
    
    token_pattern = re.compile(
        r'(>>>=|\*\*=|<<=|>>=|===|!==|\?\?=|&&=|\|\|=|\.\.\.|'
        r'>>>|<<=|>>=|\?\.|'
        r'&&|\|\||===|!==|\?\?|==|!=|<=|>=|\+\+|--|'
        r'\*\*|\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<|>>|=>|'
        r'[+\-*/%&|^~!<>=?:.,;(){}\[\]]|'
        r'[A-Za-z_$][A-Za-z0-9_$]*|'
        r'\d+(?:\.\d+)?(?:[eE][+-]?\d+)?[nN]?|'
        r'__STR__|__TMPL__)'
    )
    
    operators = []
    operands = []
    
    for m in token_pattern.finditer(source):
        tok = m.group()
        if tok in JS_KEYWORDS_AS_OPS or tok in JS_SYMBOLIC_OPS:
            operators.append(tok)
        elif tok in ("__STR__", "__TMPL__"):
            operands.append(tok)
        else:
            operands.append(tok)
    
    return operators, operands

all_js_operators = []
all_js_operands = []
js_halstead_per_file = {}

for f in js_files:
    with open(f, encoding="utf-8", errors="replace") as fh:
        src = fh.read()
    ops, opds = tokenize_js(src)
    all_js_operators.extend(ops)
    all_js_operands.extend(opds)
    rel = str(Path(f).relative_to(FRONTEND_SRC))
    js_halstead_per_file[rel] = halstead_metrics(ops, opds)

js_halstead = halstead_metrics(all_js_operators, all_js_operands)
print("\n=== JavaScript/JSX Halstead Metrics ===")
for k, v in js_halstead.items():
    if k not in ("top_operators", "top_operands"):
        print(f"  {k}: {v}")

# Combined Halstead (where mathematically meaningful)
combined_N1 = java_halstead["N1"] + js_halstead["N1"]
combined_N2 = java_halstead["N2"] + js_halstead["N2"]
combined_n1 = java_halstead["n1"] + js_halstead["n1"]  # upper bound (some shared)
combined_n2 = java_halstead["n2"] + js_halstead["n2"]  # upper bound

print("\n=== Combined Totals ===")
print(f"  Total N1: {combined_N1}")
print(f"  Total N2: {combined_N2}")
print(f"  Total N: {combined_N1 + combined_N2}")
print(f"  Note: combined n1/n2 are upper bounds; languages share some operators")

# ─────────────────────────────────────────────────────────────────────────────
# Cyclomatic Complexity (Java)
# ─────────────────────────────────────────────────────────────────────────────

# Decision keywords that increase CC
JAVA_DECISION_PATTERN = re.compile(
    r'\b(if|else\s+if|for|while|do|case|catch|&&|\|\||'
    r'\?|throw)\b'
)

def extract_methods_java(source, filepath):
    """
    Extract methods from Java source and compute cyclomatic complexity.
    CC = number_of_decision_points + 1 per method
    Decision points: if, else if, for, while, do, case, catch, &&, ||, ?
    """
    # Remove comments first
    src = re.sub(r'/\*.*?\*/', ' ', source, flags=re.DOTALL)
    src = re.sub(r'//[^\n]*', ' ', src)
    # Remove string literals
    src = re.sub(r'"(?:[^"\\]|\\.)*"', '""', src)
    src = re.sub(r"'(?:[^'\\]|\\.)'", "''", src)
    
    methods = []
    
    # Match method signatures (simplified)
    method_sig_pattern = re.compile(
        r'(?:public|private|protected|static|final|synchronized|abstract|'
        r'native|default|\s)*'
        r'(?:void|boolean|int|long|double|float|char|byte|short|String|'
        r'[A-Z][A-Za-z0-9<>\[\],\s]*)\s+'
        r'([a-z][A-Za-z0-9_]*)\s*\([^)]*\)\s*(?:throws\s+[^{]+)?\{'
    )
    
    i = 0
    lines = src.split('\n')
    
    # Approach: find method bodies by brace matching
    # Use a simpler heuristic: find lines with method declarations
    method_pattern = re.compile(
        r'(?:(?:public|private|protected|static|final|synchronized|'
        r'native|default|abstract)\s+)*'
        r'(?:void|boolean|int|long|double|float|char|byte|short|'
        r'(?:Optional|List|Map|Set|ResponseEntity|String|[A-Z][A-Za-z0-9<>\[\],\s]*)\s+)?'
        r'([a-zA-Z][A-Za-z0-9_]+)\s*\([^;{]*\)\s*(?:throws\s+[\w,\s]+)?\s*\{'
    )
    
    for m in method_pattern.finditer(src):
        method_name = m.group(1)
        # Skip class/interface/enum declarations
        if method_name in ("class", "interface", "enum", "new", "if", "for", 
                           "while", "switch", "try", "catch"):
            continue
        
        start = m.end() - 1  # position of opening brace
        # Extract body by brace matching
        depth = 0
        body_start = start
        body = []
        pos = start
        while pos < len(src):
            c = src[pos]
            if c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    body = src[body_start:pos+1]
                    break
            pos += 1
        
        if not body:
            continue
        
        # Count decision points in body
        # Remove nested classes (simplistic: count direct occurrences)
        decisions = 0
        # if / else if
        decisions += len(re.findall(r'\bif\s*\(', body))
        # for loops
        decisions += len(re.findall(r'\bfor\s*\(', body))
        # while loops  
        decisions += len(re.findall(r'\bwhile\s*\(', body))
        # do-while (do keyword)
        decisions += len(re.findall(r'\bdo\s*\{', body))
        # case statements
        decisions += len(re.findall(r'\bcase\b', body))
        # catch blocks
        decisions += len(re.findall(r'\bcatch\s*\(', body))
        # logical AND/OR
        decisions += body.count("&&")
        decisions += body.count("||")
        # ternary operator
        decisions += len(re.findall(r'\?(?!=)', body))
        
        cc = decisions + 1
        
        # Get source file name
        src_name = Path(filepath).name
        pkg = ""
        pkg_m = re.search(r'package\s+([\w.]+);', source)
        if pkg_m:
            pkg = pkg_m.group(1)
        
        methods.append({
            "file": Path(filepath).name,
            "filepath": str(Path(filepath).relative_to(BACKEND_SRC)),
            "method": method_name,
            "cc": cc,
            "decisions": decisions,
        })
    
    return methods

all_methods = []
for f in java_files:
    # Only analyze controllers, services, security (as required)
    fname = f.name
    pkg_parts = str(f).split(os.sep)
    relevant = any(p in pkg_parts for p in ["controller", "service", "security", "config", "exception"])
    with open(f, encoding="utf-8", errors="replace") as fh:
        src = fh.read()
    methods = extract_methods_java(src, f)
    for m in methods:
        m["relevant"] = relevant
    all_methods.extend(methods)

print(f"\n=== Cyclomatic Complexity Results ===")
print(f"Total methods analyzed: {len(all_methods)}")

# Filter to relevant methods (non-trivial)
relevant_methods = [m for m in all_methods if m["cc"] > 1]
all_methods_sorted = sorted(all_methods, key=lambda x: x["cc"], reverse=True)

if all_methods:
    avg_cc = sum(m["cc"] for m in all_methods) / len(all_methods)
    max_cc = max(m["cc"] for m in all_methods)
    print(f"Average CC: {avg_cc:.2f}")
    print(f"Max CC: {max_cc}")
    print("\nTop 15 methods by CC:")
    for m in all_methods_sorted[:15]:
        cat = "Low" if m["cc"] <= 5 else ("Moderate" if m["cc"] <= 10 else ("High" if m["cc"] <= 20 else "Very High"))
        print(f"  {m['method']} ({m['file']}): CC={m['cc']} [{cat}]")

# ─────────────────────────────────────────────────────────────────────────────
# Read specific methods for CFG analysis
# ─────────────────────────────────────────────────────────────────────────────

def read_file_content(fpath):
    with open(fpath, encoding="utf-8", errors="replace") as f:
        return f.read()

# Read key files for CFG
auth_service_path = BACKEND_SRC / "com/exam/service/AuthService.java"
exam_attempt_path = BACKEND_SRC / "com/exam/service/ExamAttemptService.java"
result_service_path = BACKEND_SRC / "com/exam/service/ResultService.java"
jwt_filter_path = BACKEND_SRC / "com/exam/security/JwtAuthFilter.java"

print("\n=== Reading key files for CFG analysis ===")

def extract_method_body(source, method_name):
    """Extract a specific method body from source."""
    src = re.sub(r'/\*.*?\*/', ' ', source, flags=re.DOTALL)
    src = re.sub(r'//[^\n]*', ' ', src)
    
    # Find method
    pat = re.compile(
        rf'(?:(?:public|private|protected|static|final|synchronized|override|'
        rf'abstract|native)\s+)*'
        rf'[\w<>\[\],\s]+\s+{re.escape(method_name)}\s*\([^;]*?\)\s*'
        rf'(?:throws\s+[\w,\s]+)?\s*\{{'
    )
    
    m = pat.search(src)
    if not m:
        return None, None
    
    # Extract full method including signature
    sig_start = m.start()
    brace_start = m.end() - 1
    depth = 0
    pos = brace_start
    while pos < len(src):
        if src[pos] == '{':
            depth += 1
        elif src[pos] == '}':
            depth -= 1
            if depth == 0:
                return source[sig_start:pos+1], sig_start
        pos += 1
    return None, None

# Extract specific methods
if auth_service_path.exists():
    auth_src = read_file_content(auth_service_path)
    login_body, _ = extract_method_body(auth_src, "login")
    register_body, _ = extract_method_body(auth_src, "register")
    print(f"AuthService.login extracted: {bool(login_body)}")
    print(f"AuthService.register extracted: {bool(register_body)}")
else:
    login_body = None
    register_body = None
    print("AuthService.java not found")

if exam_attempt_path.exists():
    attempt_src = read_file_content(exam_attempt_path)
    submit_body, _ = extract_method_body(attempt_src, "submitExam")
    save_answer_body, _ = extract_method_body(attempt_src, "saveAnswer")
    start_body, _ = extract_method_body(attempt_src, "startExam")
    print(f"ExamAttemptService.submitExam extracted: {bool(submit_body)}")
    print(f"ExamAttemptService.saveAnswer extracted: {bool(save_answer_body)}")
    print(f"ExamAttemptService.startExam extracted: {bool(start_body)}")
else:
    submit_body = None
    save_answer_body = None
    start_body = None
    print("ExamAttemptService.java not found")

if result_service_path.exists():
    result_src = read_file_content(result_service_path)
    calc_body, _ = extract_method_body(result_src, "calculateResult")
    print(f"ResultService.calculateResult extracted: {bool(calc_body)}")
else:
    calc_body = None
    print("ResultService.java not found")

# Print method bodies (trimmed) for CFG analysis
PRINT_LIMIT = 80  # lines
def print_method_trimmed(name, body):
    if body:
        lines = body.split('\n')
        print(f"\n--- {name} ({len(lines)} lines) ---")
        for i, line in enumerate(lines[:PRINT_LIMIT]):
            print(f"{i+1:3}: {line}")
        if len(lines) > PRINT_LIMIT:
            print(f"... ({len(lines) - PRINT_LIMIT} more lines)")

print_method_trimmed("AuthService.login", login_body)
print_method_trimmed("ExamAttemptService.submitExam", submit_body)
print_method_trimmed("ExamAttemptService.saveAnswer", save_answer_body)
print_method_trimmed("ResultService.calculateResult", calc_body)

# ─────────────────────────────────────────────────────────────────────────────
# Function Point Analysis - Endpoint Inventory
# ─────────────────────────────────────────────────────────────────────────────

print("\n=== REST Endpoint Inventory ===")

# Read all controller files
controller_dir = BACKEND_SRC / "com/exam/controller"
endpoint_inventory = []

for ctrl_file in sorted(controller_dir.glob("*.java")):
    with open(ctrl_file, encoding="utf-8", errors="replace") as f:
        src = f.read()
    
    # Remove comments
    src_clean = re.sub(r'/\*.*?\*/', ' ', src, flags=re.DOTALL)
    src_clean = re.sub(r'//[^\n]*', ' ', src_clean)
    
    # Find mapping annotations
    mappings = re.findall(
        r'@(GetMapping|PostMapping|PutMapping|DeleteMapping|PatchMapping|RequestMapping)\s*'
        r'(?:\(\s*(?:value\s*=\s*)?(?:"([^"]*)"|\{[^}]*\})\s*\))?',
        src_clean
    )
    
    methods = re.findall(
        r'(?:@(?:GetMapping|PostMapping|PutMapping|DeleteMapping|PatchMapping)[^\n]*\n\s*)'
        r'(?:@[^\n]*\n\s*)*'
        r'(?:public|private|protected)\s+[\w<>\[\],\s]+\s+([a-zA-Z][a-zA-Z0-9_]*)\s*\(',
        src
    )
    
    print(f"\n{ctrl_file.name}: {len(mappings)} endpoint mappings")
    for mp in mappings:
        print(f"  @{mp[0]}({mp[1]})")

# Count entities and DTOs
entity_dir = BACKEND_SRC / "com/exam/entity"
dto_dir = BACKEND_SRC / "com/exam/dto"
entities = list(entity_dir.glob("*.java"))
dtos = list(dto_dir.glob("*.java"))
print(f"\nEntities: {[e.stem for e in entities]}")
print(f"DTOs: {[d.stem for d in dtos]}")

# ─────────────────────────────────────────────────────────────────────────────
# Save all metrics to JSON
# ─────────────────────────────────────────────────────────────────────────────

metrics_output = {
    "project": "Digital Exam Management System",
    "analysis_date": "2026-11-03",
    "loc_metrics": {
        "counting_rules": {
            "blank": "Lines containing only whitespace",
            "comment": "Lines starting with //, *, /*, */, /**",
            "code": "All other non-blank lines",
            "total": "blank + comment + code"
        },
        "java": {
            "files": len(java_files),
            "total_lines": java_loc_total["total"],
            "code_lines": java_loc_total["code"],
            "comment_lines": java_loc_total["comment"],
            "blank_lines": java_loc_total["blank"],
        },
        "javascript_jsx": {
            "files": len(js_files),
            "total_lines": js_loc_total["total"],
            "code_lines": js_loc_total["code"],
            "comment_lines": js_loc_total["comment"],
            "blank_lines": js_loc_total["blank"],
        },
        "css": {
            "files": len(css_files),
            "total_lines": css_loc_total["total"],
            "code_lines": css_loc_total["code"],
            "comment_lines": css_loc_total["comment"],
            "blank_lines": css_loc_total["blank"],
        },
        "frontend_total": frontend_loc_total,
        "overall": overall_loc,
        "kloc": round(overall_loc["total"] / 1000, 3),
        "kloc_code_only": round(overall_loc["code"] / 1000, 3),
        "per_java_file": {str(Path(k).relative_to(BACKEND_SRC)): v for k, v in java_loc_data.items()},
        "per_frontend_file": {str(Path(k).relative_to(FRONTEND_SRC)): v for k, v in {**js_loc_data, **css_loc_data}.items()},
    },
    "halstead_metrics": {
        "methodology": (
            "Tokenization via regex. Java operators include keywords (if,for,while,etc.) "
            "and symbolic operators. Operands include identifiers, literals, numbers. "
            "String literals counted as single operand tokens. Block/line comments stripped before analysis."
        ),
        "java": {k: v for k, v in java_halstead.items() if k not in ("top_operators", "top_operands")},
        "java_top_operators": java_halstead["top_operators"],
        "java_top_operands": java_halstead["top_operands"],
        "javascript": {k: v for k, v in js_halstead.items() if k not in ("top_operators", "top_operands")},
        "js_top_operators": js_halstead["top_operators"],
        "js_top_operands": js_halstead["top_operands"],
        "combined_note": "n1/n2 combined are upper bounds; N1/N2 totals are exact sums",
        "combined_N1": combined_N1,
        "combined_N2": combined_N2,
        "combined_N": combined_N1 + combined_N2,
        "java_per_file": java_halstead_per_file,
        "js_per_file": js_halstead_per_file,
    },
    "cyclomatic_complexity": {
        "methodology": "Decision point counting: if, for, while, do, case, catch, &&, ||, ? — each adds 1. CC = decisions + 1.",
        "total_methods": len(all_methods),
        "average_cc": round(avg_cc, 2) if all_methods else 0,
        "max_cc": max_cc if all_methods else 0,
        "all_methods": sorted(all_methods, key=lambda x: x["cc"], reverse=True),
    },
    "entities": [e.stem for e in entities],
    "dtos": [d.stem for d in dtos],
}

output_path = BASE_DIR / "reports" / "metrics_summary.json"
output_path.parent.mkdir(exist_ok=True)
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(metrics_output, f, indent=2)

print(f"\n✓ Metrics saved to: {output_path}")
print("\n=== COLLECTION COMPLETE ===")

