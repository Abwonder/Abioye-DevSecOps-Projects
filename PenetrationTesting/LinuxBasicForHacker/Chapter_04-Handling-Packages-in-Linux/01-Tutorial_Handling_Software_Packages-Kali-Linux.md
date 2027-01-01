# Managing Software with apt on Kali Linux

*Chapter 4, part 1. Updated January 2027.*

[Watch the video](https://www.youtube.com/watch?v=F43gAqNcwZs) | [Part 2: lab](02-Lab_Practical_Demonstration.md) | [All lessons](../README.md)

> **Correction:** an earlier version of this page showed how to add Ubuntu repositories to Kali. **Don't do that.** It can break your system. If you already did, see [Undo a bad repository](#undo-a-bad-repository).

`apt` installs, updates and removes software on Debian-based systems such as Kali and Ubuntu.

## 1. Everyday commands

### Install

```bash
sudo apt update
sudo apt install htop
```

| Option | What it does |
|---|---|
| `-y` | Answers yes to every question. Leave it off while learning, so you can read what will change |
| `--no-install-recommends` | Skips recommended extra packages |

### Remove

```bash
sudo apt remove htop      # Keeps system-wide settings
sudo apt purge htop       # Also deletes system-wide settings
sudo apt autoremove       # Removes dependencies nothing needs now
```

Read the list before you accept `autoremove`. Neither `remove` nor `purge` deletes settings in your home folder.

### Search

```bash
apt search nmap           # Searches names and descriptions
apt show nmap             # Shows details for one package
apt list --installed      # Lists what you have
```

## 2. Update Kali

| Command | What it does |
|---|---|
| `sudo apt update` | Refreshes the list of available packages. It installs nothing |
| `sudo apt upgrade` | Upgrades packages, but never removes one |
| `sudo apt full-upgrade` | Upgrades packages, and may remove some to do it |

Kali changes constantly, so its documentation recommends `full-upgrade`:

```bash
sudo apt update
sudo apt full-upgrade
```

Check the "REMOVING" list before you accept. Don't update in the middle of a security test, because an update can break a tool you need. See [Updating Kali](https://www.kali.org/docs/general-use/updating-kali/).

### Repair an interrupted install

```bash
sudo dpkg --configure -a
sudo apt --fix-broken install
```

## 3. Repositories

A repository is a server that `apt` downloads software from.

### Where Kali keeps its settings

| Your system | File |
|---|---|
| Kali 2026.2 or later, clean install | `/etc/apt/sources.list.d/kali.sources` |
| Older installs | `/etc/apt/sources.list` |

Look at yours:

```bash
cat /etc/apt/sources.list.d/kali.sources
```

The normal content is:

```text
Types: deb
URIs: http://http.kali.org/kali/
Suites: kali-rolling
Components: main contrib non-free non-free-firmware
Signed-By: /usr/share/keyrings/kali-archive-keyring.pgp
```

| Line | Meaning |
|---|---|
| `Types` | `deb` means ready-to-install packages |
| `URIs` | The server address |
| `Suites` | The Kali branch |
| `Components` | The groups of packages to include |
| `Signed-By` | The key that proves the packages are genuine |

On an older install, the same setting is one line in `/etc/apt/sources.list`:

```text
deb http://http.kali.org/kali kali-rolling main contrib non-free non-free-firmware
```

An up-to-date older install can convert to the new format. The command keeps a backup:

```bash
sudo apt modernize-sources
```

Source: [Kali network repositories](https://www.kali.org/docs/general-use/kali-apt-sources/).

### Never mix in another system's repositories

Don't add Ubuntu or Debian repositories to Kali. Kali calls this the most common reason its systems break.

### Add a software maker's repository safely

First check whether Kali already has the program:

```bash
apt search <name>
```

If it doesn't, and the maker provides a repository that supports Debian or Kali:

1. Use the instructions on the maker's own website.
2. Save the key in its own file.
3. Put the repository in its own file, never inside `kali.sources`.
4. Use `Signed-By`, so the key is trusted for that repository only.

Here is the pattern, using Visual Studio Code. These are [Microsoft's own steps](https://code.visualstudio.com/docs/setup/linux).

**Save the key:**

```bash
sudo apt install wget gpg
wget -qO- https://packages.microsoft.com/keys/microsoft.asc | sudo gpg --dearmor -o /usr/share/keyrings/microsoft.gpg
```

**Create the repository file:**

```bash
sudo tee /etc/apt/sources.list.d/vscode.sources > /dev/null <<'EOF'
Types: deb
URIs: https://packages.microsoft.com/repos/code
Suites: stable
Components: main
Architectures: amd64,arm64
Signed-By: /usr/share/keyrings/microsoft.gpg
EOF
```

**Install:**

```bash
sudo apt update
sudo apt install code
```

Older guides use `apt-key add` or `apt-key adv`. That tool is [deprecated](https://manpages.debian.org/bookworm/apt/apt-key.8.en.html), and a key added that way is trusted for every repository.

### Undo a bad repository

If you followed the old version of this lesson, look for the lines it added:

```bash
grep -rnE 'ubuntu|launchpad' /etc/apt/sources.list /etc/apt/sources.list.d/
```

If you find the `webupd8team` file, delete it:

```bash
sudo rm /etc/apt/sources.list.d/webupd8team-java.list
```

If the Ubuntu `focal` line is in `/etc/apt/sources.list`, open the file, delete only that line and save:

```bash
sudo nano /etc/apt/sources.list
```

Then refresh:

```bash
sudo apt update
```

This stops new packages coming from the wrong place. It does not replace any Ubuntu packages you already installed. If programs are already failing, a fresh install is often quicker than a repair.

### Keep a package at its current version

```bash
sudo apt-mark hold <package>
apt-mark showhold
sudo apt-mark unhold <package>
```

A held package gets no security updates, so release it when you can.

## 4. Other ways to install

### Synaptic

Synaptic is a graphical package manager:

```bash
sudo apt install synaptic
```

### GitHub

Check `apt` first. Packages from Kali are signed and get updates, while code from GitHub may not.

```bash
git clone https://github.com/<user>/<repo>.git
cd <repo>
less README.md
```

Then follow that project's own instructions. There is no single install command that works for every project. Before you run any installer, especially with `sudo`:

- Check that you have the real project, not a copy with a similar name.
- Read the install script.
- Try unfamiliar tools in a virtual machine first.

## 5. Common problems

| Message | Try this |
|---|---|
| `Unable to locate package` | Run `sudo apt update`, check the spelling, then check your repository file |
| `Unmet dependencies` | Run `sudo apt --fix-broken install` |
| `Could not get lock` | Another program is using `apt`. Wait for it to finish. Don't delete the lock file |
| `NO_PUBKEY` or a signature error | Don't turn off signature checks. See [Kali's page on the expired signing key](https://www.kali.org/docs/general-use/gpgkey-expiry/) |

## Challenge

1. Find out which repository file your Kali uses.
2. Use `apt show` to find which packages `nmap` depends on.
3. Install `htop`, put it on hold, prove that it is held, then release it.

<details>
<summary>Show the answers</summary>

```bash
ls /etc/apt/sources.list /etc/apt/sources.list.d/
apt show nmap | grep '^Depends'
sudo apt install htop
sudo apt-mark hold htop
apt-mark showhold
sudo apt-mark unhold htop
```

</details>

**Next:** [Part 2: search and inspect packages](02-Lab_Practical_Demonstration.md)
