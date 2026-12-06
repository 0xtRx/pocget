# pocget

An interactive console for finding and downloading public proof-of-concept
(PoC) and exploit code from GitHub, backed by a local clone of
[ycdxsb/PocOrExp_in_Github](https://github.com/ycdxsb/PocOrExp_in_Github).

Think of it as searchsploit for the PoC repos scattered across GitHub:
search by CVE id or keyword, pick from the matches, and clone the one you
want into your working folder.

<img width="604" height="316" alt="Screenshot 2026-12-06 164239" src="https://github.com/user-attachments/assets/98f31a0c-5c80-4ed3-8b72-eac2ec1833b0" />


## Features

- Interactive console, started with a single `pocget` command
- Search by CVE id (e.g. `CVE-2023-50164`) or keyword (e.g. `apache struts`)
- Multi-word search matches across a CVE's description and its repo links
- Select results by number, range (`1-4`), list (`1,3,5`), or `all`
- Clone chosen PoCs into any folder you set at runtime with `dir` (default: where you started the pocget command)
- Update the local index with `update`

## Requirements

- Python 3.6+
- git

## Install

    git clone https://github.com/0xtRx/pocget.git
    cd pocget
    python3 install.py

The installer clones the PoC index into `~/.local/share/pocget/` and installs the `pocget` command into `/usr/local/bin`. 
After it prints "ready", run `pocget`.

## Usage

Start the console:

    pocget

<img width="608" height="349" alt="image" src="https://github.com/user-attachments/assets/c260f86a-bdc3-49ff-8787-935f02a1d7f4" />


Inside the console:

    search CVE-2023-50164      find PoCs for a CVE
    apache struts              bare text is treated as a search
    dir ./loot                 set the download folder
    update                     refresh the local index (git pull)
    index                      show the index path and status
    help                       list commands
    exit                       quit

After a search, enter the number(s) of the repos to clone. They land in the
current download folder (where you launched pocget, unless you change it
with `dir`).

## Uninstall

    python3 install.py --uninstall

Removes the command, the config, and the downloaded index.

## A word of caution

These PoCs are collected automatically from public GitHub repos.
Read the code before you run it, and run it inside a disposable VM. 
Use this tool only against systems you are authorized to test.

## Credits

- PoC index data: [ycdxsb/PocOrExp_in_Github](https://github.com/ycdxsb/PocOrExp_in_Github)

<a href="https://www.buymeacoffee.com/0xtRx" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" style="height: 60px !important;width: 217px !important;" ></a>
