# Lab: Search and Inspect Packages

*Chapter 4, part 2. Updated January 2027.*

[Watch the video](https://www.youtube.com/watch?v=F43gAqNcwZs) | [Part 1: apt basics](01-Tutorial_Handling_Software_Packages-Kali-Linux.md) | [All lessons](../README.md)

> **Correction:** an earlier version of this page used `apt show -o json` and a package called `python3-apt-json`. They don't work, so this version uses `dpkg-query` instead.

Version numbers in the sample output will differ on your machine.

## 1. Search

```bash
sudo apt update
apt search nmap
```

Search looks at names **and** descriptions. To search names only:

```bash
apt search --names-only nmap
```

With several words, `apt` shows packages that match all of them:

```bash
apt search network scanner
```

## 2. Inspect before you install

```bash
apt show nmap
```

The lines to read first:

| Line | What it tells you |
|---|---|
| `Version` | The version you would get |
| `Maintainer` | Who looks after the package |
| `Depends` | What else it needs |
| `Installed-Size` | The disk space it needs |
| `APT-Sources` | The repository it comes from |

To compare your installed version with the available one:

```bash
apt policy nmap
```

## 3. See what you have

```bash
apt list --installed | less
apt list --upgradable
apt list --installed | grep python
```

`apt` may warn that it "does not have a stable CLI interface". That means its output can change, so use `dpkg-query` in scripts (section 6).

## 4. Connect files to packages

```bash
dpkg -L nmap               # Files that belong to nmap
dpkg -S /usr/bin/nmap      # The package that owns this file
```

This is useful in an investigation. If no package owns a program in a system folder, find out how it got there.

To search packages you have **not** installed, use `apt-file`:

```bash
sudo apt install apt-file
sudo apt-file update
apt-file search bin/ifconfig
```

## 5. Walkthrough: find a password cracker

You need a password cracker but don't know the package name.

```bash
apt search password crack       # 1. Find candidates
apt show john                   # 2. Inspect one
apt policy john                 # 3. Is it already installed?
sudo apt install john           # 4. Install it
```

Only crack passwords that you own or have written permission to test.

## 6. Output for scripts

### Names and versions

```bash
dpkg-query -W -f '${Package} ${Version}\n' | head
```

### Upgradable packages

```bash
apt list --upgradable 2>/dev/null | awk -F'[/ ]' 'NR>1 {print $1, $3}'
```

| Part | Meaning |
|---|---|
| `-F'[/ ]'` | Splits each line at a slash or a space |
| `NR>1` | Skips the "Listing..." heading |
| `$1, $3` | Prints the name and the new version |

### One field

```bash
dpkg-query -W -f '${Depends}\n' nmap
```

### JSON

`apt` has no option for JSON package details. Build it from `dpkg-query`, then let `jq` check and format it:

```bash
sudo apt install jq
dpkg-query -W -f '{"package":"${Package}","version":"${Version}"}\n' | jq -s . > packages.json
jq '.[] | select(.package == "nmap")' packages.json
```

Keep a file like this from a clean machine. Later, you can compare it with a new one to see what changed.

## 7. Dependencies

```bash
apt-cache depends metasploit-framework      # What it needs
apt-cache rdepends nmap                     # What needs nmap
```

Don't pipe an upgrade into `parallel` to make it faster. It doesn't speed up `apt`, and it hides the questions `apt` asks.

## Challenge

1. Which package provides `ifconfig`?
2. Which package owns `/usr/bin/passwd`?
3. Save a JSON list of your packages, install `htop`, then prove what changed.

<details>
<summary>Show the answers</summary>

1. `net-tools`. Use `apt-file search bin/ifconfig`.
2. `passwd`. Use `dpkg -S /usr/bin/passwd`.
3. Run these commands. If you already have `htop`, pick another small package:

```bash
dpkg-query -W -f '{"package":"${Package}","version":"${Version}"}\n' | jq -s . > before.json
sudo apt install htop
dpkg-query -W -f '{"package":"${Package}","version":"${Version}"}\n' | jq -s . > after.json
diff before.json after.json
```

</details>

## Quick reference

| Command | Use |
|---|---|
| `apt search <word>` | Find packages |
| `apt show <package>` | Read the details |
| `apt policy <package>` | Compare installed and available versions |
| `dpkg -L <package>` | List a package's files |
| `dpkg -S <file>` | Find the package that owns a file |
| `dpkg-query -W -f '...'` | Get output for a script |
