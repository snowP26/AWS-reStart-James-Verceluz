# Week 02 - Linux Fundamentals

| Day | What I Practiced |
| - | - |
| **1** | Amazon Linux AMI, Linux Command Line, Linux Users and Groups |
| **2** | Editing Files in Linux, Working with the Linux File System, Working with Files in Linux |
| **3** | Managing File Permissions, Working with Linux Commands, Managing Linux Processes |
| **4** | Bash Shell, Bash Shell Scripting |
| **5** | Software Management, Managing Log Files |

Practice files from this week:

- [`bash-shell/`](bash-shell/): variable practice and the [Lab 254 challenge](bash-shell/lab-254/)
- [`vim-practice/`](vim-practice/): vim scratch file and key reference ([`vim-cheatsheet.jpg`](vim-cheatsheet.jpg))

---

## Day 1: Command Line, Users and Groups

**Lab:** I created several users from scratch, created the groups myself, and assigned each user to its group.

### Key commands

| Command | What it does |
| - | - |
| `sudo useradd alice` | Create a user |
| `sudo passwd alice` | Set the user's password |
| `sudo groupadd developers` | Create a group |
| `sudo usermod -aG developers alice` | Add the user to a group (keep their other groups) |
| `id alice` / `groups alice` | Show a user's groups |
| `cat /etc/passwd` / `cat /etc/group` | Where users and groups are stored |
| `whoami` | Show which user I am right now |

> **Watch out:** `usermod -G developers alice` without `-a` *replaces* all of alice's extra groups instead of adding one. Always use `-aG`.

### `sudo` vs `su`

| | `sudo <command>` | `su - <user>` |
| - | - | - |
| What it does | Runs **one command** as root | **Switches** to another user (root by default) until you `exit` |
| Password asked | **Your own** password | The **target user's** password |
| Who can use it | Users allowed in sudoers (on Amazon Linux, the `wheel` group) | Anyone who knows that user's password |
| Logged? | Every command is logged to `/var/log/secure` | Only the switch is logged |

`sudo` is the safer default: you get root for one command, and there is a record of what you ran.

### Chaining commands: `&&` vs `;` vs `|`

| Operator | Meaning | Example |
| - | - | - |
| `&&` | Run the next command **only if** the previous one succeeded | `mkdir logs && cd logs` |
| `;` | Run the next command **no matter what** | `cd /nowhere ; ls` (`ls` still runs) |
| `\|` | Send the **output** of the left command as **input** to the right one | `ls -l \| grep .sh` |
| `\|\|` | Run the next command **only if** the previous one failed | `cd logs \|\| echo "no logs folder"` |

"Succeeded" means the command's exit status was `0`. Check it with `echo $?`.

---

## Day 2: Editing Files and the File System

### vim vs nano

| | vim | nano |
| - | - | - |
| Style | **Modal**: normal mode for commands, insert mode for typing | **Modeless**: you just type |
| Save | `Esc` then `:w` | `Ctrl+O` |
| Quit | `:q` (`:q!` to discard, `:wq` to save and quit) | `Ctrl+X` |
| Search | `/word` | `Ctrl+W` |
| Cut / paste a line | `dd` / `p` | `Ctrl+K` / `Ctrl+U` |
| Best for | Fast editing once learned. Installed on almost every server | Quick edits, beginner-friendly, shortcuts shown at the bottom |

See [`vim-practice/`](vim-practice/) for my vim notes.

### File commands

| Command | What it does |
| - | - |
| `ls -la` | List all files, including hidden ones, with details |
| `mkdir -p a/b/c` | Create nested folders in one go |
| `cp file.txt backup.txt` | Copy (`cp -r` for folders) |
| `mv old.txt new.txt` | Move **or** rename |
| `rm file.txt` | Delete (`rm -r` for folders). There is no recycle bin |

### Absolute vs relative paths

- **`/file/file.txt`** is an **absolute** path. It starts with `/`, so it always begins at the root of the file system, no matter where I am.
- **`file/file.txt`** is a **relative** path. It starts from my **current directory** (`pwd`), so it points somewhere different depending on where I run it.

That's why the Lab 254 script must be run from its own folder: it uses the relative path `files/`.

| Shortcut | Means |
| - | - |
| `.` | Current directory |
| `..` | Parent directory |
| `~` | My home directory (`/home/<user>`) |

---

## Day 3: Permissions and Processes

### `chmod`: numbers and letters

Each file has permissions for **u**ser (owner), **g**roup, and **o**thers. Each permission has a number: **r = 4, w = 2, x = 1**. Add them up for each group:

| Number | Letters | Common use |
| - | - | - |
| `755` | `rwxr-xr-x` | Scripts and folders: owner can edit, everyone can run/read |
| `644` | `rw-r--r--` | Normal files: owner edits, everyone reads |
| `600` | `rw-------` | Private files, e.g. SSH keys |
| `400` | `r--------` | AWS `.pem` key files (SSH refuses keys others can read) |

Letter form changes one part without touching the rest:

```bash
chmod u+x script.sh     # give the owner execute
chmod g-w notes.txt     # take write away from the group
chmod o=r report.txt    # set others to read-only
```

### Pipes and redirection

| Symbol | Meaning | Example |
| - | - | - |
| `\|` | Output of one command → input of the next | `cat /etc/passwd \| grep alice` |
| `>` | Write output to a file (**overwrites**) | `ls > files.txt` |
| `>>` | **Append** output to a file | `date >> log.txt` |
| `2>` | Send **errors** to a file | `ls /nowhere 2> errors.txt` |
| `2>&1` | Send errors to the same place as normal output | `./script.sh > all.txt 2>&1` |

**When to use which:** use `|` when another **command** should process the output. Use `>` or `>>` when the output should be saved in a **file**.

### Processes: `ps aux`, `top`, `kill`

`ps aux` takes a snapshot of every running process. The letters mean:

- **a**: processes from **all** users, not just me
- **u**: **user**-oriented format (shows who owns each process, plus CPU and memory)
- **x**: also include processes with no terminal (background services like `sshd`)

Columns to know: `USER` (owner), `PID` (process ID, used by `kill`), `%CPU`, `%MEM`, `STAT` (state: `R` running, `S` sleeping, `Z` zombie), and `COMMAND`.

```bash
ps aux | grep sshd      # find a specific process (the grep line itself also shows up)
top                     # live, updating view. Press q to quit
kill 1234               # ask process 1234 to stop (SIGTERM)
kill -9 1234            # force it to stop (SIGKILL). Use it as a last resort
```

`ps aux` is a photo, `top` is a live video.

---

## Day 4: Bash Shell Scripting

Learning Bash felt like learning another programming language. The basics I covered:

```bash
#!/bin/bash                         # shebang: run this file with bash

NAME="james"                        # variable (no spaces around =)
echo "Hi $NAME, you are $USER"      # use variables with $

read -p "Enter a name: " PREFIX     # get user input

if [ -d files ]; then               # condition (-d = "is a directory")
  echo "files/ exists"
else
  mkdir files
fi

for i in {1..5}; do                 # loop
  touch "files/${PREFIX}${i}"
done

COUNT=$(ls files | wc -l)           # command substitution: save output in a variable
echo "There are $COUNT files"
```

Run a script: `chmod +x script.sh` then `./script.sh`.

My practice scripts:

- [`bash-shell/bash-practice.sh`](bash-shell/bash-practice.sh): variables and `$USER`
- [`bash-shell/lab-254/`](bash-shell/lab-254/): creates the next 25 files for a name, plus `clear-files.sh` to reset

### Why this matters for AWS: EC2 user data

When launching an EC2 instance, you can paste a Bash script into **User data**. It runs as root on the first boot, so every new instance sets itself up the same way:

```bash
#!/bin/bash
yum update -y
yum install -y httpd
systemctl enable --now httpd
echo "Hello from $(hostname)" > /var/www/html/index.html
```

This is exactly the "package repetitive commands" idea from my reflection below.

---

## Day 5: Software Management and Logs

### `yum` / `dnf`

Amazon Linux 2 uses `yum`. Amazon Linux 2023 uses `dnf`, and `yum` still works there as an alias.

| Command | What it does |
| - | - |
| `sudo yum install -y httpd` | Install a package (`-y` = don't ask) |
| `sudo yum remove httpd` | Uninstall |
| `sudo yum update -y` | Update everything |
| `yum search nginx` | Find a package |
| `yum list installed` | List installed packages |

### Logs in `/var/log`

| Where | What's in it |
| - | - |
| `/var/log/secure` | Logins, `sudo` use, SSH attempts |
| `/var/log/messages` | General system messages |
| `/var/log/cron` | Scheduled job runs |
| `last` | Login history: who logged in, from where, and when (reads `/var/log/wtmp`) |
| `lastlog` | The most recent login for **each** user |
| `journalctl` | systemd's log. On Amazon Linux 2023 this replaces many of the files above |

Reading logs is mostly the Day 3 tools:

```bash
sudo tail -n 20 /var/log/secure          # last 20 lines
sudo tail -f /var/log/messages           # follow new lines live (Ctrl+C to stop)
sudo grep "Failed password" /var/log/secure | wc -l   # count failed logins
```

### Practice: make my own log file

Logs were the hardest topic for me, so here is a small script that ties together Bash, `>>`, and pipes:

```bash
#!/bin/bash
LOG="my-app.log"
echo "$(date '+%Y-%m-%d %H:%M:%S') INFO  script started by $USER" >> "$LOG"
ls /nowhere 2>> "$LOG" || echo "$(date '+%Y-%m-%d %H:%M:%S') ERROR could not list /nowhere" >> "$LOG"
echo "$(date '+%Y-%m-%d %H:%M:%S') INFO  script finished" >> "$LOG"
```

Run it a few times, then read it like a real log: `tail my-app.log`, `grep ERROR my-app.log`, `grep -c INFO my-app.log`.

---

## Self-Quiz

<details>
<summary>1. What's the difference between <code>mkdir test && cd test</code> and <code>mkdir test ; cd test</code>?</summary>

With `&&`, `cd` only runs if `mkdir` succeeded. With `;`, `cd` runs even if `mkdir` failed.
</details>

<details>
<summary>2. What does <code>chmod 640 file.txt</code> give each group?</summary>

Owner `rw-` (6), group `r--` (4), others `---` (0).
</details>

<details>
<summary>3. I ran <code>echo hi > notes.txt</code> twice. How many lines are in the file?</summary>

One line, because `>` overwrites. Use `>>` to append.
</details>

<details>
<summary>4. Why use <code>sudo</code> instead of <code>su</code> to become root?</summary>

`sudo` gives root for one command, uses your own password, and logs every command. `su` gives you a full root shell until you exit.
</details>

<details>
<summary>5. How do I find and stop a frozen <code>python</code> process?</summary>

`ps aux | grep python` to get its PID, then `kill <PID>`. Use `kill -9 <PID>` only if it won't stop.
</details>

<details>
<summary>6. How do I see who logged in to this server recently?</summary>

`last` for the login history, `lastlog` for each user's most recent login, and `/var/log/secure` for the details.
</details>

<details>
<summary>7. My script works in its folder but fails with "No such file or directory" from my home folder. Why?</summary>

The script uses a relative path, which is resolved from the directory I run it in. Run it from its folder, or use an absolute path.
</details>

---

## Reflection

### What was hardest

**Logs** were the hardest part of the week. I can find `/var/log` and check who signed in last, but I need more experience reading logs and creating log files myself before it feels natural.

**Pipes and redirection** also confused me at first. It clicked after I tried them in different situations and saw *when* and *why* each one was needed. The rule I landed on: `|` hands output to another command, while `>` and `>>` save it to a file.

### What I still need to review

- `ps aux`: what each letter does and how to read its columns (notes are in Day 3)

### Most useful for AWS cloud work

**Bash scripting and common commands.** As a cloud administrator, packaging repetitive commands into a script would make spinning up and configuring EC2 instances faster and more consistent (for example, through EC2 user data). Knowing the commonly used Linux commands will also help when I need to troubleshoot Linux servers and devices.

### Next steps

- Practice `ssh`, `curl`, and `yum` more
- **Break things on purpose** and understand why they broke. Ideas:
  - `chmod 644` an SSH key and try to connect. Read the error, then fix it with `chmod 400`
  - `chmod -x` a script and run it. What's the error?
  - Add a user to a group with `usermod -G` (no `-a`) and check what happened with `id`
  - Install a package, stop its service, and find the evidence in the logs
  - `curl` a URL that doesn't exist and check the exit code with `echo $?`
