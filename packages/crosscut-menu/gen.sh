#!/bin/sh
# Generate the crosscut XDG menu tree from the tool catalog (tools.tsv).
#
# Single source of truth is tools.tsv [SPEC §5, §7 crosscut-menu row, F8/F26].
# Output: one .directory per category (each with an icon), one .desktop per
# catalogued tool (category icon + a launcher that opens a terminal which STAYS
# OPEN and presents the tool, via crosscut-launch), one "Install extra tools"
# entry (opens the graphical Extras installer), and the XDG .menu nesting them
# under a top-level "crosscut" menu (branded with the crosscut logo).
#
# F26: a tool's launcher must never advertise a missing executable as installed.
# Every .desktop carries TryExec=<command>; XDG/Xfce hides or greys a launcher
# whose TryExec is not on PATH, so only installed tools appear runnable.
#
# Usage: gen.sh [TOOLS_TSV] [OUTDIR]
set -eu

here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
tsv=${1:-"$here/../../tools.tsv"}
stage=${2:-$(mktemp -d)}
root="$stage/menudata"

[ -f "$tsv" ] || { echo "gen.sh: catalog not found: $tsv" >&2; exit 1; }

rm -rf "$root"
mkdir -p "$root/desktop-directories" "$root/applications" \
         "$root/xdg/menus/applications-merged"

# Category order + display names (SPEC §5, the 17 crosscut categories).
cats="recon:Reconnaissance vuln:Vulnerability_Analysis web:Web_Applications \
passwords:Password_Attacks wireless:Wireless exploit:Exploitation \
c2:Command_&_Control \
sniff-spoof:Sniffing_&_Spoofing post-exploit:Post-Exploitation \
forensics:Forensics reversing:Reverse_Engineering crypto-stego:Crypto_&_Stego \
reporting:Reporting hardware:Hardware cloud:Cloud privacy:Privacy_&_Anonymity \
malware:Malware_Analysis"

# Category -> icon name (freedesktop/Adwaita names present in the image; an
# unknown name simply falls back to a generic icon, never worse than before).
icon_for() {
	case "$1" in
	recon)        echo system-search ;;
	vuln)         echo dialog-warning ;;
	web)          echo applications-internet ;;
	passwords)    echo dialog-password ;;
	wireless)     echo network-wireless ;;
	exploit)      echo application-x-executable ;;
	c2)           echo network-transmit-receive ;;
	sniff-spoof)  echo network-wired ;;
	post-exploit) echo applications-system ;;
	forensics)    echo edit-find ;;
	reversing)    echo applications-engineering ;;
	crypto-stego) echo application-certificate ;;
	reporting)    echo x-office-document ;;
	hardware)     echo preferences-desktop-peripherals ;;
	cloud)        echo network-server ;;
	privacy)      echo security-high ;;
	malware)      echo security-low ;;
	*)            echo applications-utilities ;;
	esac
}
# Flatten the map for awk (cat=icon,cat=icon,...).
iconmap=""
for pair in $cats; do c=${pair%%:*}; iconmap="$iconmap$c=$(icon_for "$c"),"; done

# --- .directory files: top menu (crosscut logo), categories, extras ----------
cat > "$root/desktop-directories/crosscut.directory" <<EOF
[Desktop Entry]
Type=Directory
Name=Crosscut
Comment=Crosscut security tools, grouped by category
Icon=crosscut
EOF

for pair in $cats; do
	cat=${pair%%:*}; name=$(echo "${pair#*:}" | tr '_' ' ')
	cat > "$root/desktop-directories/crosscut-$cat.directory" <<EOF
[Desktop Entry]
Type=Directory
Name=$name
Comment=crosscut $name tools
Icon=$(icon_for "$cat")
EOF
done

cat > "$root/desktop-directories/crosscut-extras.directory" <<EOF
[Desktop Entry]
Type=Directory
Name=Extras
Comment=Licence-blocked tools installed with consent via crosscut-extras
Icon=system-software-install
EOF

# --- Security Labs: browser links to CTF / practice-lab platforms ------------
cat > "$root/desktop-directories/crosscut-labs.directory" <<EOF
[Desktop Entry]
Type=Directory
Name=Security Labs
Comment=CTF and practice-lab platforms
Icon=applications-education
EOF

emit_lab() {  # <name> <url> <keywords>
	lid=$(printf '%s' "$1" | tr '[:upper:] ' '[:lower:]-')
	cat > "$root/applications/crosscut-lab-$lid.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=$1
GenericName=Security lab / CTF platform
Comment=Open $1 in your browser
Exec=xdg-open "$2"
Icon=applications-internet
Terminal=false
Categories=X-crosscut-labs;
Keywords=$3;ctf;lab;practice;
EOF
}
emit_lab "Hack The Box"         "https://app.hackthebox.com"           "htb;hackthebox;pentest"
emit_lab "TryHackMe"           "https://tryhackme.com"                "thm;tryhackme"
emit_lab "PortSwigger Academy"  "https://portswigger.net/web-security" "web;burp;academy;owasp"
emit_lab "pwn.college"          "https://pwn.college"                  "pwn;binary;exploitation"
emit_lab "OverTheWire"         "https://overthewire.org/wargames/"    "wargames;linux;shell"
emit_lab "VulnHub"             "https://www.vulnhub.com"              "vm;boot2root;images"

# Local containerized practice targets — crosscut-lab runs them as rootless
# podman containers (podman-docker is in the image) and opens the browser.
emit_local_lab() {  # <name> <id> <keywords> <comment>
	cat > "$root/applications/crosscut-lab-$2.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=$1
GenericName=Local practice target (container)
Comment=$4
Exec=crosscut-lab $2
TryExec=crosscut-lab
Icon=applications-internet
Terminal=true
Categories=X-crosscut-labs;
Keywords=$3;ctf;lab;practice;vulnerable;container;podman;
EOF
}
emit_local_lab "OWASP Juice Shop" "juice-shop" "owasp;web;juiceshop" "Run OWASP Juice Shop locally in a podman container (localhost:3000)"
emit_local_lab "DVWA"             "dvwa"        "dvwa;web;sqli;xss"   "Run Damn Vulnerable Web App locally in a podman container (localhost:8080)"

# --- Incident Response: on-demand SIEM / timeline stacks (podman-compose) -----
cat > "$root/desktop-directories/crosscut-ir.directory" <<EOF
[Desktop Entry]
Type=Directory
Name=Incident Response
Comment=On-demand SIEM / log / timeline stacks for onsite IR
Icon=applications-system
EOF
emit_stack() {  # <name> <id> <keywords> <comment>
	cat > "$root/applications/crosscut-stack-$2.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=$1
GenericName=IR / SIEM stack (container)
Comment=$4
Exec=crosscut-stack $2 up
TryExec=crosscut-stack
Icon=applications-system
Terminal=true
Categories=X-crosscut-ir;
Keywords=$3;siem;ir;incident;response;logs;timeline;container;podman;
EOF
}
emit_stack "Timesketch" "timesketch" "timesketch;plaso;timeline;forensic" "Forensic timeline platform (Timesketch + Plaso) — podman-compose, localhost:5000"
emit_stack "Wazuh"      "wazuh"      "wazuh;siem;xdr;detection"           "All-in-one SIEM/XDR (Wazuh) — podman-compose, localhost:443"
emit_stack "Elastic (ELK)" "elastic" "elastic;elk;kibana;logs"            "Elasticsearch + Kibana log stack — podman-compose, localhost:5601"

# --- "Install extra tools": open the graphical Extras installer [SPEC §7.1] ---
# Prefer the yad GUI (crosscut-extras-gui); TryExec gates it on being present.
cat > "$root/applications/crosscut-extras-install.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=Install extra tools
GenericName=Licence-blocked tool installer
Comment=Review and install licence-blocked tools (e.g. Burp Suite) with consent
TryExec=crosscut-extras-gui
Exec=crosscut-extras-gui
Icon=system-software-install
Terminal=false
Categories=X-crosscut-extras;
Keywords=extras;licence;license;fetch;burp;install;
EOF

# --- Root Terminal: a root login shell, like Kali's Root Terminal -------------
cat > "$root/applications/crosscut-root-terminal.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=Root Terminal
GenericName=Root shell
Comment=Open a terminal with a root login shell (sudo -i)
TryExec=crosscut-root-terminal
Exec=crosscut-root-terminal
Icon=utilities-terminal
Terminal=false
Categories=X-crosscut-system;
Keywords=root;shell;sudo;terminal;admin;privileged;
EOF

# --- Firewall control: open inbound on demand to catch reverse shells / host -----
# payloads, then lock back down. The base image is default-DROP inbound [S3], which
# otherwise blocks callbacks. These run in a terminal (crosscut-fw holds the window
# + prompts for sudo). ponytail: emit one .desktop per verb in a small loop.
emit_fw() {  # <verb> <Name> <Comment> <icon> <keywords>
	cat > "$root/applications/crosscut-fw-$1.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=$2
GenericName=Firewall control
Comment=$3
TryExec=crosscut-fw
Exec=crosscut-fw $1
Icon=$4
Terminal=true
Categories=X-crosscut-system;
Keywords=$5
EOF
}
emit_fw offense  "Firewall: Offense Mode" "Open common handler ports (443,4444,8080,…) to catch reverse shells — runtime only" security-low        "firewall;offense;reverse;shell;handler;c2;listener;callback;"
emit_fw lockdown "Firewall: Lockdown"     "Close all runtime-opened ports; return to default-DROP inbound"                     security-high       "firewall;lockdown;close;drop;secure;"
emit_fw status   "Firewall: Status"       "Show the default zone and any runtime-opened inbound ports"                         network-firewall    "firewall;status;ports;zone;"

# --- WRAITH-ESP: browser-hook framework (BeEF successor), launched via rootless --
# podman. Installed on demand via Extras to /opt/wraith-esp; crosscut-wraith builds
# + runs it. X-crosscut-c2 places it in the C2 menu. TryExec gates on the launcher.
cat > "$root/applications/crosscut-wraith.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=WRAITH-ESP (browser hook)
GenericName=Browser-hooking framework
Comment=BeEF-successor browser hook / operator console (install via Extras first) — authorized testing only
TryExec=crosscut-wraith
Exec=crosscut-wraith
Icon=network-transmit-receive
Terminal=true
Categories=X-crosscut-c2;
Keywords=wraith;beef;browser;hook;xss;c2;exploit;operator;
EOF

# --- More C2 frameworks (install on demand via Extras; launched here) ---------
cat > "$root/applications/crosscut-metasploit.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=Metasploit Console
GenericName=Exploitation framework
Comment=msfconsole with auto firewall (opens handler ports, reverts on exit) — install via Extras; authorized testing only
TryExec=crosscut-metasploit
Exec=crosscut-metasploit
Icon=network-transmit-receive
Terminal=true
Categories=X-crosscut-c2;
Keywords=metasploit;msf;msfconsole;exploit;c2;handler;payload;
EOF
cat > "$root/applications/crosscut-merlin.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=Merlin (C2 server)
GenericName=Post-exploitation C2
Comment=HTTP/2+HTTP/3+DNS C2 server (install via Extras first) — authorized testing only
TryExec=crosscut-merlin
Exec=crosscut-merlin
Icon=network-transmit-receive
Terminal=true
Categories=X-crosscut-c2;
Keywords=merlin;c2;command;control;post-exploitation;http2;
EOF
cat > "$root/applications/crosscut-mythic.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=Mythic (C2 framework)
GenericName=Post-exploitation C2
Comment=Multi-agent collaborative C2 with web UI (install via Extras first) — authorized testing only
TryExec=crosscut-mythic
Exec=crosscut-mythic
Icon=network-transmit-receive
Terminal=true
Categories=X-crosscut-c2;
Keywords=mythic;c2;command;control;post-exploitation;docker;
EOF
cat > "$root/applications/crosscut-empire.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=PowerShell Empire
GenericName=Post-exploitation C2
Comment=Empire C2 + Starkiller web UI via rootless podman (pulls on first run) — authorized testing only
TryExec=crosscut-empire
Exec=crosscut-empire
Icon=network-transmit-receive
Terminal=true
Categories=X-crosscut-c2;
Keywords=empire;powershell;c2;command;control;post-exploitation;starkiller;
EOF
cat > "$root/applications/crosscut-starkiller.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=Starkiller
GenericName=Empire web UI
Comment=Open the Starkiller web UI (PowerShell Empire's GUI; start Empire first)
TryExec=crosscut-starkiller
Exec=crosscut-starkiller
Icon=network-transmit-receive
Terminal=true
Categories=X-crosscut-c2;
Keywords=starkiller;empire;gui;c2;web;ui;
EOF

# --- Engagement workspace scaffolder (crosscut-engagement) --------------------
cat > "$root/applications/crosscut-engagement.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=New Engagement
GenericName=Engagement workspace
Comment=Create a dated ~/engagements/<client> workspace (recon/scans/loot/evidence/notes/report)
TryExec=crosscut-engagement
Exec=env _MENU=1 crosscut-engagement new
Icon=folder-new
Terminal=true
Categories=X-crosscut-system;
Keywords=engagement;workspace;client;project;notes;loot;report;
EOF
cat > "$root/applications/crosscut-engagement-bb.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=New Bug-Bounty Program
GenericName=Bug-bounty workspace
Comment=Create a ~/bugbounty/<program> workspace (scope/recon/findings/reports + report template)
TryExec=crosscut-engagement
Exec=env _MENU=1 crosscut-engagement bb
Icon=folder-new
Terminal=true
Categories=X-crosscut-system;
Keywords=bugbounty;bug;bounty;program;scope;recon;hackerone;bugcrowd;
EOF
cat > "$root/applications/crosscut-playbooks.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=Playbooks (offline refs)
GenericName=Pentest/bug-bounty references
Comment=Fetch & grep offline HackTricks, PayloadsAllTheThings, GTFOBins, LOLBAS, OWASP WSTG
TryExec=crosscut-playbooks
Exec=crosscut-launch crosscut-playbooks "Playbooks"
Icon=accessories-dictionary
Terminal=true
Categories=X-crosscut-system;
Keywords=playbook;hacktricks;payloads;gtfobins;lolbas;wstg;cheatsheet;reference;
EOF
cat > "$root/applications/crosscut-playbooks-browse.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=Browse Playbooks
GenericName=Open the playbooks folder
Comment=Open the installed offline playbooks in the file manager (install them first via Playbooks)
TryExec=crosscut-playbooks
Exec=crosscut-playbooks open
Icon=folder-documents
Terminal=false
Categories=X-crosscut-system;
Keywords=playbook;browse;read;hacktricks;payloads;gtfobins;lolbas;wstg;reference;
EOF
cat > "$root/applications/crosscut-stack-bbrf.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=BBRF backend (CouchDB)
GenericName=Bug-bounty recon database
Comment=Start the BBRF CouchDB backend (crosscut-stack bbrf). Install the bbrf client from Extras.
Exec=crosscut-stack bbrf up
TryExec=crosscut-stack
Icon=network-server
Terminal=true
Categories=X-crosscut-system;
Keywords=bbrf;bugbounty;recon;couchdb;database;scope;asset;
EOF

# --- First-run welcome / posture panel (re-show on demand) --------------------
cat > "$root/applications/crosscut-welcome.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=Crosscut Welcome
GenericName=Posture & getting started
Comment=Show the Crosscut welcome / security-posture panel again
TryExec=crosscut-welcome
Exec=crosscut-welcome --force
Icon=crosscut
Terminal=false
Categories=X-crosscut-system;
Keywords=welcome;help;posture;firewall;getting;started;
EOF

# --- One .desktop per catalogued tool, generated from tools.tsv --------------
# Columns (1-indexed): 1 id 2 tool 3 summary 6 category 9 status 10 rpm
#                     12 tier 14 offline 15 privileges
awk -F'\t' -v dir="$root/applications" -v iconmap="$iconmap" '
BEGIN {
	n = split(iconmap, kv, ",");
	for (i = 1; i <= n; i++) { if (kv[i] == "") continue;
		eq = index(kv[i], "="); icon[substr(kv[i],1,eq-1)] = substr(kv[i],eq+1); }
}
NR==1 { next }
$9 == "skip" { next }
{
	id=$1; tool=$2; summary=$3; cat=$6; status=$9; rpm=$10;
	tier=$12; offline=$14; priv=$15;

	cmd = tool;
	if (tool !~ /^[A-Za-z0-9._+-]+$/) cmd = id;
	ic = (cat in icon) ? icon[cat] : "applications-utilities";

	conn = (offline=="" ? "unknown" : offline);
	meta = "tier: " tier " · privileges: " priv " · network: " conn;
	comment = summary " — " meta;

	f = dir "/crosscut-" id ".desktop";
	# Do not clobber a hand-written launcher emitted earlier: the C2 tools
	# merlin/mythic/metasploit/starkiller have custom crosscut-* launchers with
	# firewall integration; the generic catalog entry would point at a bare binary.
	if (system("test -e \"" f "\"") == 0) next;
	print "[Desktop Entry]"                        > f;
	print "Type=Application"                        >> f;
	print "Version=1.0"                             >> f;
	print "Name=" tool                             >> f;
	print "Comment=" comment                       >> f;
	print "Icon=" ic                               >> f;
	print "TryExec=" cmd                           >> f;
	# crosscut-launch opens a terminal that STAYS open and presents the tool
	# (name + command + help hint) instead of the bare command flashing and
	# exiting. Quoting: display name may contain spaces.
	print "Exec=crosscut-launch " cmd " \"" tool "\"" >> f;
	print "Terminal=true"                          >> f;
	print "Categories=X-crosscut-" cat ";"         >> f;
	print "Keywords=" cat ";security;" tier ";"    >> f;
	print "X-Crosscut-Category=" cat               >> f;
	print "X-Crosscut-Tier=" tier                  >> f;
	print "X-Crosscut-Privileges=" priv            >> f;
	print "X-Crosscut-Connectivity=" conn          >> f;
	print "X-Crosscut-Status=" status              >> f;
	print "X-Crosscut-Package=" rpm                >> f;
	close(f);
	n2++;
}
END { printf "  %d tool launchers\n", n2 > "/dev/stderr" }
' "$tsv"

# --- The XDG .menu: nest categories + extras under a top-level "crosscut" ----
menu="$root/xdg/menus/applications-merged/crosscut.menu"
{
	echo '<!DOCTYPE Menu PUBLIC "-//freedesktop//DTD Menu 1.0//EN" "http://www.freedesktop.org/standards/menu-spec/menu-1.0.dtd">'
	echo '<Menu>'
	echo '  <Name>Applications</Name>'
	echo '  <Menu>'
	echo '    <Name>crosscut</Name>'
	echo '    <Directory>crosscut.directory</Directory>'
	for pair in $cats; do
		cat=${pair%%:*}
		printf '    <Menu>\n'
		printf '      <Name>crosscut-%s</Name>\n' "$cat"
		printf '      <Directory>crosscut-%s.directory</Directory>\n' "$cat"
		printf '      <Include><Category>X-crosscut-%s</Category></Include>\n' "$cat"
		printf '    </Menu>\n'
	done
	printf '    <Menu>\n'
	printf '      <Name>crosscut-extras</Name>\n'
	printf '      <Directory>crosscut-extras.directory</Directory>\n'
	printf '      <Include><Filename>crosscut-extras-install.desktop</Filename></Include>\n'
	printf '      <Include><Filename>crosscut-root-terminal.desktop</Filename></Include>\n'
	printf '      <Include><Filename>crosscut-fw-offense.desktop</Filename></Include>\n'
	printf '      <Include><Filename>crosscut-fw-lockdown.desktop</Filename></Include>\n'
	printf '      <Include><Filename>crosscut-fw-status.desktop</Filename></Include>\n'
	printf '      <Include><Filename>crosscut-engagement.desktop</Filename></Include>\n'
	printf '      <Include><Filename>crosscut-engagement-bb.desktop</Filename></Include>\n'
	printf '      <Include><Filename>crosscut-playbooks.desktop</Filename></Include>\n'
	printf '      <Include><Filename>crosscut-playbooks-browse.desktop</Filename></Include>\n'
	printf '      <Include><Filename>crosscut-stack-bbrf.desktop</Filename></Include>\n'
	printf '      <Include><Filename>crosscut-welcome.desktop</Filename></Include>\n'
	printf '      <Include><Category>X-crosscut-extras</Category></Include>\n'
	printf '    </Menu>\n'
	# Security Labs: ALSO duplicated as a submenu under Crosscut (an app entry may
	# belong to several menus), so the labs/links stay reachable inside Crosscut.
	printf '    <Menu>\n'
	printf '      <Name>crosscut-labs</Name>\n'
	printf '      <Directory>crosscut-labs.directory</Directory>\n'
	printf '      <Include><Category>X-crosscut-labs</Category></Include>\n'
	printf '    </Menu>\n'
	echo '  </Menu>'
	# Security Labs as a TOP-LEVEL menu (sorts alphabetically, e.g. between Office
	# and System). Same directory + category as the Crosscut submenu above, so the
	# same labs/links appear in both places.
	printf '  <Menu>\n'
	printf '    <Name>crosscut-labs</Name>\n'
	printf '    <Directory>crosscut-labs.directory</Directory>\n'
	printf '    <Include><Category>X-crosscut-labs</Category></Include>\n'
	printf '  </Menu>\n'
	# Incident Response remains a top-level menu.
	printf '  <Menu>\n'
	printf '    <Name>crosscut-ir</Name>\n'
	printf '    <Directory>crosscut-ir.directory</Directory>\n'
	printf '    <Include><Category>X-crosscut-ir</Category></Include>\n'
	printf '  </Menu>\n'
	echo '</Menu>'
} > "$menu"

echo "  16 category .directory files + top + extras + labs + ir" >&2
echo "  1 .menu, 1 extras entry, 6 lab links, 2 local container labs, 3 IR stacks" >&2

tar czf "$here/menudata.tar.gz" -C "$stage" menudata
echo "wrote $here/menudata.tar.gz" >&2

[ -n "${2:-}" ] || rm -rf "$stage"
