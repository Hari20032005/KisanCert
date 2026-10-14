"""Scripted mutation testing for a Prolog rule base.

usage:  python3 prolog_mutate.py generate  <rules.pl> <outdir>      -> writes m0001.pl ... + manifest.json
        python3 prolog_mutate.py run       <repo_copy_dir> <outdir> [workers]   -> runs the test suite against each valid mutant
Stage 1 = golden cases only (-k golden_case); stage 2 (only if stage 1 survived) = whole suite.
"""
import json, os, re, subprocess, sys, shutil, tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

REGION = (272, 609)            # 1-based inclusive: constants .. unlawful_denial
INSTR = (119, 192)             # instrument registry (dates)

CMP = [("@=<", "@<"), ("@>=", "@>"), ("=<", "<"), (">=", ">"), ("@<", "@=<"), ("@>", "@>="), ("<", "=<"), (">", ">=")]
TOK = re.compile(r"@=<|@>=|=<|>=|@<|@>|(?<![-=:\\\\])<|(?<![-=:\\\\])>")


def mask_quotes(s):
    return re.sub(r"'(?:[^'\\]|\\.)*'", lambda m: "Q" * len(m.group(0)), s)


def split_comment(line):
    m = mask_quotes(line)
    i = m.find("%")
    return (line, "") if i < 0 else (line[:i], line[i:])


def gen(rules_path):
    lines = open(rules_path).read().split("\n")
    muts = []

    def add(op, ln, new_line, desc, extra_delete=None):
        new = list(lines)
        new[ln] = new_line
        if extra_delete is not None:
            new[extra_delete[0]] = extra_delete[1]
        muts.append({"op": op, "line": ln + 1, "desc": desc, "text": "\n".join(new)})

    for ln in range(REGION[0] - 1, REGION[1]):
        code, com = split_comment(lines[ln])
        if not code.strip():
            continue
        masked = mask_quotes(code)
        # 1. comparison flips
        for m in TOK.finditer(masked):
            tok = m.group(0)
            new_tok = dict(CMP)[tok]
            add("CMP", ln, code[:m.start()] + new_tok + code[m.end():] + com, f"`{tok}` -> `{new_tok}` :: {code.strip()}")
        # 2. numeric boundary +1 / -1 on literals of 2+ digits
        for m in re.finditer(r"(?<![A-Za-z_\d.])(\d{2,})(?![\d.A-Za-z_])", masked):
            v = int(m.group(1))
            for dv in (1, -1):
                add("NUM", ln, code[:m.start()] + str(v + dv) + code[m.end():] + com, f"{v} -> {v+dv} :: {code.strip()}")
        # 3. cut removal
        for m in re.finditer(r"!", masked):
            add("CUT", ln, code[:m.start()] + "true" + code[m.end():] + com, f"cut removed :: {code.strip()}")
        # 4. negation removal
        for m in re.finditer(r"\\\+\s*", masked):
            add("NOT", ln, code[:m.start()] + code[m.end():] + com, f"negation removed :: {code.strip()}")
        # 5. outcome atom swap in controlling_clause heads
        mh = re.match(r"(controlling_clause\(F, )(deny|approve|mandatory_review)(, .*)", code)
        if mh:
            for alt in ("deny", "approve", "mandatory_review"):
                if alt != mh.group(2):
                    add("ATOM", ln, mh.group(1) + alt + mh.group(3) + com, f"outcome {mh.group(2)} -> {alt} :: {code.strip()}")
        # 6. delete a body goal (a line that is exactly one indented goal ending in , or .)
        if re.match(r"^\s{2,}[a-z\\].*[,.]\s*$", code) and ":-" not in code and "->" not in code:
            if code.rstrip().endswith("."):
                j = ln - 1
                while j >= 0 and (not lines[j].strip() or lines[j].lstrip().startswith("%")):
                    j -= 1
                prev, pcom = split_comment(lines[j])
                if prev.rstrip().endswith(","):
                    add("DEL", ln, "", f"goal deleted :: {code.strip()}", extra_delete=(j, prev.rstrip()[:-1] + "." + pcom))
            else:
                add("DEL", ln, "", f"goal deleted :: {code.strip()}")
    # 7. registry date shifts (From / Until of each instrument)
    for ln in range(INSTR[0] - 1, INSTR[1]):
        m = re.match(r"^(\s+')(\d{4}-\d{2}-\d{2})(', ')(\d{4}-\d{2}-\d{2})(', (?:')?)(\d{4}-\d{2}-\d{2}|open)(.*)$", lines[ln])
        if not m or m.group(4) == "1900-01-01":
            continue
        for which, grp in (("From", 4), ("Until", 6)):
            val = m.group(grp)
            if val == "open":
                continue
            d = date.fromisoformat(val)
            for dd in (1, -1):
                nd = (d + timedelta(days=dd)).isoformat()
                parts = list(m.groups())
                parts[grp - 1] = nd
                add("DATE", ln, "".join(parts), f"{which} {val} -> {nd} :: {lines[ln].strip()}")
    return muts


def valid(path):
    r = subprocess.run(["swipl", "-q", "-g", f"load_files('{path}',[silent(true)])", "-t", "halt"],
                       capture_output=True, text=True, timeout=60)
    return r.returncode == 0 and "ERROR" not in r.stderr and "Syntax error" not in r.stderr


RUNNER = '''
import sys, os
sys.path.insert(0, os.getcwd())
import src.rules.engine as E
E.EntitlementEngine.__init__.__defaults__ = (sys.argv[1],)
import pytest
stage = sys.argv[2]
args = ["-p", "no:cacheprovider", "-x", "--no-header", "-W", "ignore", "-q", "-o", "addopts="]
if stage == "golden": args += ["-k", "golden_case"]
rc = pytest.main(args + ["tests"])
sys.exit(int(rc))
'''


def run_one(repo, mpath, stage):
    r = subprocess.run([sys.executable, "-c", RUNNER, mpath, stage], cwd=repo, capture_output=True, text=True, timeout=900)
    return r.returncode, r.stdout[-600:]


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "generate":
        rules, out = sys.argv[2], sys.argv[3]
        os.makedirs(out, exist_ok=True)
        muts = gen(rules)
        man = []
        with ThreadPoolExecutor(8) as ex:
            paths = []
            for i, m in enumerate(muts, 1):
                p = os.path.join(out, f"m{i:04d}.pl")
                open(p, "w").write(m["text"])
                paths.append(p)
            oks = list(ex.map(valid, paths))
        for i, (m, p, ok) in enumerate(zip(muts, paths, oks), 1):
            man.append({"id": i, "path": p, "op": m["op"], "line": m["line"], "desc": m["desc"], "valid": ok})
        json.dump(man, open(os.path.join(out, "manifest.json"), "w"), indent=1)
        from collections import Counter
        print("generated", len(man), "valid", sum(x["valid"] for x in man), dict(Counter((x["op"], x["valid"]) for x in man)))
    elif cmd == "run":
        base, out = sys.argv[2], sys.argv[3]
        workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
        man = [m for m in json.load(open(os.path.join(out, "manifest.json"))) if m["valid"]]
        copies = []
        for w in range(workers):
            d = tempfile.mkdtemp(prefix=f"mutrepo{w}_", dir=os.path.dirname(out))
            shutil.rmtree(d); shutil.copytree(base, d, ignore=shutil.ignore_patterns("__pycache__"))
            copies.append(d)
        import queue
        qs = queue.Queue()
        for d in copies: qs.put(d)

        def work(m):
            d = qs.get()
            try:
                rc, tail = run_one(d, m["path"], "golden")
                m["golden_rc"] = rc
                if rc == 0:                                   # survived golden cases -> run the whole suite
                    rc2, tail2 = run_one(d, m["path"], "full")
                    m["full_rc"] = rc2
                    m["status"] = "SURVIVED" if rc2 == 0 else "killed_by_other_tests"
                    m["tail"] = tail2 if rc2 else ""
                else:
                    m["status"] = "killed_by_golden"
            except Exception as e:
                m["status"] = "error:" + repr(e)[:80]
            finally:
                qs.put(d)
            print(m["id"], m["op"], m["status"], flush=True)
            return m
        with ThreadPoolExecutor(workers) as ex:
            res = list(ex.map(work, man))
        json.dump(res, open(os.path.join(out, "results.json"), "w"), indent=1)
        from collections import Counter
        print(Counter(r["status"] for r in res))
