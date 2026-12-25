# Crosscut system-wide shell defaults (login shells).
# Installed as /etc/profile.d/crosscut-defaults.sh.

# Restrictive default file creation mask: owner rwx, group rx, world nothing.
umask 027

# Wordlist discovery path, for tools and command-line shortcuts. WORDLISTS is
# the Kali-style /usr/share/wordlists farm (crosscut-defaults); SECLISTS is the
# full SecLists tree once fetched via `crosscut-extras install seclists`. Use
# e.g. `ffuf -w $WORDLISTS/rockyou.txt` or `hydra -P $SECLISTS/Passwords/...`.
export WORDLISTS=/usr/share/wordlists
export SECLISTS=/usr/share/seclists
