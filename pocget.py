#!/usr/bin/env python3
"""
pocget - interactive fetcher for public GitHub PoC/Exp code, backed by a
local clone of ycdxsb/PocOrExp_in_Github. Like msfconsole, but it just
finds and downloads the proof-of-concept repo you need.

Run with no arguments to open the console:

    pocget

"""
import glob
import os
import re
import subprocess
import sys

__version__ = "1.0"

DEFAULT_INDEX = os.path.expanduser("~/.local/share/pocget/PocOrExp_in_Github")

def _resolve_index():
    env = os.environ.get("POCGET_INDEX")
    if env:
        return os.path.expanduser(env)
    try:
        with open(os.path.expanduser("~/.config/pocget/index")) as f:
            p = f.read().strip()
            if p:
                return os.path.expanduser(p)
    except OSError:
        pass
    return DEFAULT_INDEX

INDEX = _resolve_index()
URL_RE = re.compile(r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")

# Colors
_USE_COLOR = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None
def c(t, code):  return f"\033[{code}m{t}\033[0m" if _USE_COLOR else t
def bold(t):   return c(t, "1")
def green(t):  return c(t, "32")
def cyan(t):   return c(t, "36")
def yellow(t): return c(t, "33")
def red(t):    return c(t, "31")
def brand(t):  return c(t, "38;2;155;193;57")	# #9BC139


def find(term):
    tokens = term.lower().split()
    if not tokens:
        return []
    seen, results = set(), []
    for md in glob.glob(os.path.join(INDEX, "**", "*.md"), recursive=True):
        try:
            with open(md, encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except OSError:
            continue
        # one CVE per block
        # CVE's description still matches that CVE's repo links
        for block in re.split(r"(?m)^#{1,6}\s", text):
            low = block.lower()
            if all(tok in low for tok in tokens):
                for url in URL_RE.findall(block):
                    url = url.rstrip(").,;")
                    if "PocOrExp_in_Github" in url or url in seen:
                        continue
                    seen.add(url)
                    results.append(url)
    return results


def clone(url, dest):
    name = url.rstrip("/").split("/")[-1]
    target = os.path.join(dest, name)
    if os.path.exists(target):
        print(yellow(f"  [=] already have {name}"))
        return
    print(green(f"  [+] cloning {name}"))
    subprocess.run(["git", "clone", "--depth", "1", url, target])


def update():
    if not os.path.isdir(INDEX):
        print(red(f"  [!] index not found at {INDEX}"))
        print(f"      git clone https://github.com/ycdxsb/PocOrExp_in_Github.git {INDEX}")
        return
    print(cyan(f"  [*] updating {INDEX}"))
    subprocess.run(["git", "-C", INDEX, "pull", "--ff-only"])


def parse_selection(sel, n):
    if sel == "all":
        return list(range(1, n + 1))
    picks = []
    for part in sel.replace(",", " ").split():
        if "-" in part:
            a, _, b = part.partition("-")
            if a.isdigit() and b.isdigit():
                picks += list(range(int(a), int(b) + 1))
        elif part.isdigit():
            picks.append(int(part))
    return [i for i in dict.fromkeys(picks) if 1 <= i <= n]


def do_search(term, dest):
    results = find(term)
    if not results:
        print(red(f"  [!] no PoC repos found for '{term}'\n"))
        return
    print(bold(f"\n  {len(results)} result(s) for '{term}':"))
    for i, url in enumerate(results, 1):
        print(f"   {cyan(str(i).rjust(3))}  {url}")
    print()
    sel = input("  download # (e.g. 3, 1-4, all, enter=back): ").strip().lower()
    if not sel:
        print()
        return
    picks = parse_selection(sel, len(results))
    if not picks:
        print(red("  [!] invalid selection\n"))
        return
    os.makedirs(dest[0], exist_ok=True)
    for i in picks:
        clone(results[i - 1], dest[0])
    print(green(f"  [*] saved to {dest[0]}") + yellow("  - read it before you run it\n"))


BANNER = r"""
$$$$$$$\   $$$$$$\   $$$$$$\   $$$$$$\  $$$$$$$$\ $$$$$$$$\ 
$$  __$$\ $$  __$$\ $$  __$$\ $$  __$$\ $$  _____|\__$$  __|
$$ |  $$ |$$ /  $$ |$$ /  \__|$$ /  \__|$$ |         $$ |   
$$$$$$$  |$$ |  $$ |$$ |      $$ |$$$$\ $$$$$\       $$ |   
$$  ____/ $$ |  $$ |$$ |      $$ |\_$$ |$$  __|      $$ |   
$$ |      $$ |  $$ |$$ |  $$\ $$ |  $$ |$$ |         $$ |   
$$ |       $$$$$$  |\$$$$$$  |\$$$$$$  |$$$$$$$$\    $$ |   
\__|       \______/  \______/  \______/ \________|   \__|   
                                                            
"""


def help_text():
    print(f"""
  {bold('commands')}
    search <term>   find PoCs by CVE id or keyword (or just type the term)
    update          update the local index (git pull)
    dir [path]      show or change the download folder
    index           show the index path and status
    help            show this help
    exit            quit
""")


def console():
    print(brand(BANNER))
    print(f"  {bold('pocget')} v{__version__}  -  GitHub PoC/Exp fetcher   {brand('made by tRx')}")
    if not os.path.isdir(INDEX):
        print(red(f"  [!] index not found at {INDEX} - run 'update' or set POCGET_INDEX"))
    help_text()
    dest = [os.getcwd()]
    while True:
        try:
            shown = dest[0].replace(os.path.expanduser("~"), "~")
            raw = input(f"  {green('pocget')}({cyan(shown)}) > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not raw:
            continue
        cmd, _, arg = raw.partition(" ")
        cmd, arg = cmd.lower(), arg.strip()
        if cmd in ("exit", "quit", "q"):
            break
        elif cmd in ("help", "?", "h"):
            help_text()
        elif cmd in ("update", "u"):
            update()
        elif cmd == "index":
            state = "ok" if os.path.isdir(INDEX) else "MISSING"
            print(f"  index: {INDEX}  [{state}]")
        elif cmd in ("dir", "cd", "path"):
            if arg:
                dest[0] = os.path.abspath(os.path.expanduser(arg))
                print(f"  download folder -> {dest[0]}")
            else:
                print(f"  download folder: {dest[0]}")
        elif cmd in ("search", "s"):
            term = arg or input("  CVE or keyword: ").strip()
            if term:
                do_search(term, dest)
        else:
            do_search(raw, dest)
    print("  bye")


if __name__ == "__main__":
    console()
