"""Legacy test-results summariser. DO NOT EDIT: this is the behaviour you must preserve.

Input: lines of a CSV-ish report, one result per line: ``name,status,seconds``
e.g. ``test_login,PASS,1.20``. Blank lines and lines starting with ``#`` are ignored.
"""

results = []  # module-level state (yes, really)


def summarize(lines, ignore=[]):
    global results
    results = []
    bad = 0
    for l in lines:
        if l.strip() != "":
            if not l.strip().startswith("#"):
                parts = l.strip().split(",")
                if len(parts) == 3:
                    n = parts[0].strip()
                    s = parts[1].strip().upper()
                    try:
                        t = float(parts[2])
                    except:
                        t = None
                    if t != None and t >= 0:
                        if s == "PASS" or s == "FAIL" or s == "SKIP":
                            if n in ignore:
                                pass
                            else:
                                results.append([n, s, t])
                        else:
                            bad = bad + 1
                    else:
                        bad = bad + 1
                else:
                    bad = bad + 1
    p = 0
    f = 0
    sk = 0
    failed = []
    slow = None
    for r in results:
        if r[1] == "PASS":
            p = p + 1
        if r[1] == "FAIL":
            f = f + 1
            failed.append(r[0])
        if r[1] == "SKIP":
            sk = sk + 1
        if r[1] != "SKIP":
            if slow == None or r[2] > slow[1]:
                slow = (r[0], r[2])
    if p + f > 0:
        rate = round(p * 100.0 / (p + f), 1)
    else:
        rate = 0.0
    failed.sort()
    return {
        "passed": p,
        "failed": f,
        "skipped": sk,
        "malformed": bad,
        "pass_rate": rate,
        "failures": failed,
        "slowest": slow,
    }
