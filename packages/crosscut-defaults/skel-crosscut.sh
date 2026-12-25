# Crosscut per-account shell defaults for new users.
# Installed as /etc/skel/.bashrc.d/crosscut.sh and sourced by Fedora's default
# ~/.bashrc (which sources everything in ~/.bashrc.d/). Applies to interactive
# shells; the system-wide umask is set in /etc/profile.d/crosscut-defaults.sh.

umask 027
HISTCONTROL=ignoreboth

# Crosscut CTF conveniences (interactive shells). Edit or extend freely — this
# file is yours. $WORDLISTS / $SECLISTS are exported system-wide (see
# /etc/profile.d/crosscut-defaults.sh).
alias wordlists='ls -1 "$WORDLISTS" 2>/dev/null'          # list the wordlist farm
alias serve='python3 -m http.server'                      # quick file server (add a port)
alias vpnip='ip -4 -br addr show tun0 2>/dev/null | awk "{print \$3}"'  # your CTF VPN IP (tun0)
alias ll='ls -lah --color=auto'

# Enhanced interactive bash: fzf (history/file search) + a git-aware two-line
# prompt. (zsh users get an equivalent setup from ~/.zshrc.)
[ -f /usr/share/fzf/shell/key-bindings.bash ] && . /usr/share/fzf/shell/key-bindings.bash
__cc_git() { git branch --show-current 2>/dev/null | sed 's/.*/ (&)/'; }
PS1='\[\e[36m\]\u@\h\[\e[0m\] \[\e[33m\]\w\[\e[32m\]$(__cc_git)\[\e[0m\]\n\[\e[35m\]crosscut\[\e[0m\] \$ '
