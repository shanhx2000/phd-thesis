---
name: remote-host
description: Connect this development host to a remote run host (a GPU server) over SSH - reuse or create a key, add an ssh config alias with connection reuse, have the human install the public key, verify non-interactive login, then probe the host read-only and record it in R02. Use when the user says "set up a connection to <server>", "run this on <server>", "copy my key to <server>", or work must run on a machine other than the one the agent is on.
---

# remote-host

Agents develop on one machine and run on another. This is the procedure for getting from
"the human named a server" to "the agent can run `ssh <alias> <cmd>` without a prompt", and
for writing down what that server is. The red lines in `G03` §1 apply on the remote host
exactly as on this one; asking first is still required for weights, large writes and GPUs.

Terms: **dev host** = the machine the agent runs on; **run host** = the remote server;
**alias** = the `Host` name in `~/.ssh/config`; **MFA** = multi-factor authentication (e.g. a
push to a phone); **ControlMaster** = SSH connection sharing, so one authenticated connection
is reused by later commands.

## Hard rules

- **Never write a private key, password, token or `authorized_keys` content into the repo**,
  a note, a report or a chat message. Only the public-key **fingerprint** may be recorded.
  `.gitignore` blocks the usual key filenames as a backstop, not as permission.
- **The human types every password and MFA prompt.** An agent cannot answer an interactive
  prompt; do not try to script around it (`sshpass`, expect, keys without consent).
- **Never generate a new key, or overwrite one, without asking.** An existing key is usually
  already trusted by GitHub and other hosts; replacing it breaks them.
- **Do not edit `~/.ssh/config` without saying so.** Back it up first; append, never rewrite.

## 1. Facts first (read-only, agent)

```bash
ls -la ~/.ssh/                                     # which keys exist, permissions
for k in ~/.ssh/id_*.pub; do ssh-keygen -lf "$k"; done
grep -n -A6 -i "<hostname-or-alias>" ~/.ssh/config # is the host already configured?
timeout 10 bash -c 'cat </dev/null >/dev/tcp/<hostname>/22' && echo "port 22 reachable"
```

If the human already has a working entry on another machine (their laptop), ask for it and
copy the `HostName` / `User` / alias, never the `IdentityFile` path (it is that machine's).

## 2. Key (agent proposes, human approves)

- **An `id_ed25519` already exists:** reuse it (default). Say which key and its fingerprint.
- **None exists, or the human wants a dedicated key:**
  `ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_<alias> -C "<user>@<dev-host> -> <alias>"`.
  The human decides on a passphrase; with one, the agent will need `ssh-agent` running.

## 3. Config entry (agent, after saying so)

```bash
mkdir -p ~/.ssh/cm && chmod 700 ~/.ssh/cm
cp ~/.ssh/config ~/.ssh/config.bak.$(date +%Y%m%d) 2>/dev/null || true
cat >> ~/.ssh/config <<'EOF'

Host <alias>
    HostName <hostname>
    User <remote-user>
    IdentityFile ~/.ssh/<key>
    IdentitiesOnly yes
    ControlMaster auto
    ControlPath ~/.ssh/cm/%r@%h:%p
    ControlPersist 8h
    ServerAliveInterval 60
EOF
chmod 600 ~/.ssh/config
```

`ControlPersist` keeps one authenticated connection open for 8 h, so an MFA prompt is answered
once per session instead of once per command. `IdentitiesOnly` stops SSH from offering every
key it knows, which some servers count as failed attempts.

## 4. Install the public key (human)

Give the human both options; they run whichever works.

- **A — from the dev host** (asks for the remote password, maybe MFA; the human runs it, e.g.
  with a leading `!` in Claude Code's prompt):
  `ssh-copy-id -i ~/.ssh/<key>.pub <alias>`
- **B — from a machine that already has key access** (when the run host refuses passwords):
  `ssh <alias> "mkdir -p ~/.ssh && chmod 700 ~/.ssh && echo '<one line from <key>.pub>' >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"`
  Tell the human to paste the line from `cat ~/.ssh/<key>.pub` themselves; quote only the
  fingerprint in chat.

## 5. Verify non-interactively (agent)

```bash
ssh -o BatchMode=yes -o ConnectTimeout=15 <alias> 'hostname'
```

`BatchMode=yes` fails instead of prompting, so success means the agent can run commands
unattended. On failure: `ssh -v -o BatchMode=yes <alias> true 2>&1 | tail -20` and look for
which key was offered and why it was refused (wrong user, permissions on the remote `~/.ssh`,
key not in `authorized_keys`).

## 6. Probe and record (agent)

```bash
bash agents/skills/remote-host/scripts/probe_remote.sh <alias>
```

Read-only: GPUs and current load, who else is on them, scheduler, RAM, disks, home usage,
conda envs, internet reach. Copy the result into `R02` §8 (one table per run host, dated,
with the command column) and point out to the human anything that blocks the planned work:
no free GPU, a nearly full disk, GPUs too old for a data type, no scheduler and no lease tool.

Then ask, before any heavy action on the run host:
1. where large files may go (and the free space there, measured now);
2. how GPUs are shared there — a scheduler, this repo's lease tool (the run host needs its own
   lease directory; `G03` §3), or by agreement — and whether a partly used GPU may be shared.
   On a CEI server (halo, lighthouse) also apply `agents/instructions/CEI/CEI-01-SHARED-GPUS.md`:
   GPU 0 there is preemptible;
3. whether the agent runs jobs itself over SSH or hands the commands to the human.

## 7. Day-to-day use

- Code goes dev → run host with `rsync -az --exclude <results> <src>/ <alias>:<dst>/`;
  results come back the other way. Weights and caches never travel.
- Long jobs run inside `tmux` on the run host (`ssh <alias> tmux new -d -s <name> '<cmd>'`)
  so a dropped connection does not kill them; log to a file the agent can `tail` over SSH.
- Re-run §6 before anything large: shared run hosts change by the hour (`G03` §2).
