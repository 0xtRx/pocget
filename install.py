#!/usr/bin/env python3
"""
install.py - set up pocget: clone the PoC index, record its path, and install
the pocget command into /usr/local/bin.

    python3 install.py                  # install
    python3 install.py --uninstall      # remove command, config, and index
    python3 install.py --index-path /opt/pocget/PocOrExp_in_Github
"""
import argparse
import os
import shutil
import subprocess
import sys

INDEX_URL = "https://github.com/ycdxsb/PocOrExp_in_Github.git"
DEFAULT_INDEX = os.path.expanduser("~/.local/share/pocget/PocOrExp_in_Github")
CONFIG = os.path.expanduser("~/.config/pocget/index")
SYSTEM_BIN = "/usr/local/bin"
CMD = os.path.join(SYSTEM_BIN, "pocget")
HERE = os.path.dirname(os.path.abspath(__file__))


def rmdir_if_empty(d):
    try:
        os.rmdir(d)
    except OSError:
        pass


def install(index):
    src = os.path.join(HERE, "pocget.py")
    if shutil.which("git") is None:
        sys.exit("[!] git is required but was not found in PATH")
    if not os.path.isfile(src):
        sys.exit(f"[!] pocget.py not found next to installer ({src})")

    # 1. clone the index if it is not already there
    if os.path.isdir(os.path.join(index, ".git")):
        print(f"[=] index already present at {index}")
    else:
        print(f"[+] cloning index -> {index}")
        os.makedirs(os.path.dirname(index), exist_ok=True)
        if subprocess.run(["git", "clone", "--depth", "1", INDEX_URL, index]).returncode != 0:
            sys.exit("[!] index clone failed")

    # 2. index path
    os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
    with open(CONFIG, "w") as f:
        f.write(index + "\n")
    print(f"[+] index path saved -> {CONFIG}")

    # 3. install the command into /usr/local/bin
    print(f"[+] installing pocget -> {CMD}  (sudo)")
    subprocess.run(["sudo", "cp", src, CMD], check=True)
    subprocess.run(["sudo", "chmod", "755", CMD], check=True)

    print("\n[*] done. ready - run:  pocget")


def uninstall():
    # 1. command
    if os.path.exists(CMD):
        print(f"[-] removing {CMD}  (sudo)")
        subprocess.run(["sudo", "rm", "-f", CMD])
    else:
        print(f"[=] no command at {CMD}")

    # 2. config
    index = None
    if os.path.isfile(CONFIG):
        with open(CONFIG) as f:
            index = f.read().strip()
        print(f"[-] removing {CONFIG}")
        os.remove(CONFIG)
        rmdir_if_empty(os.path.dirname(CONFIG))
    index = index or DEFAULT_INDEX

    # 3. index
    if os.path.isdir(index):
        print(f"[-] removing index {index}")
        shutil.rmtree(index, ignore_errors=True)
        rmdir_if_empty(os.path.dirname(index))
    else:
        print(f"[=] no index at {index}")

    print("\n[*] uninstalled.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--index-path", default=DEFAULT_INDEX, help="where to clone the PoC index")
    ap.add_argument("--uninstall", action="store_true",help="remove the command, config, and index")
    args = ap.parse_args()

    if os.geteuid() == 0 and os.environ.get("SUDO_USER"):
        print("[!] run this as your normal user, not with sudo.")
        print("    it will ask for sudo on its own when it needs it.")
        sys.exit(1)

    if args.uninstall:
        uninstall()
    else:
        install(os.path.abspath(os.path.expanduser(args.index_path)))


if __name__ == "__main__":
    main()
