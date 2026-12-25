Name:           wifite
Version:        2.2.5
Release:        1%{?dist}
Summary:        Automated wireless auditor using the aircrack-ng suite

License:        GPL-2.0-only
URL:            https://github.com/derv82/wifite2
Source0:        %{url}/archive/refs/tags/%{version}.tar.gz#/wifite2-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  python3-devel

# Runtime driver tools; wifite orchestrates these external binaries.
Requires:       python3
Requires:       aircrack-ng
Recommends:     wireshark-cli
Recommends:     reaver

%description
wifite is a tool to automate wireless auditing. It wraps the aircrack-ng
suite, reaver, tshark and related tools to attack WEP, WPA/WPA2 and WPS
networks with a single command.

%prep
%setup -q -n wifite2-%{version}

%build
# Upstream setup.py uses removed distutils and imports the package at build
# time; install the pure-python package tree directly instead.

%install
# The importable package, runnable as `python3 -m wifite`.
mkdir -p %{buildroot}%{python3_sitelib}
cp -a wifite %{buildroot}%{python3_sitelib}/wifite
# Drop the packaged tests from the installed tree.
rm -rf %{buildroot}%{python3_sitelib}/wifite/tests
# Upstream ships library modules as 0755 with `#!/usr/bin/env python` shebangs.
# They are imported (run via `python3 -m wifite`), not executed directly, so
# strip the shebang line and make them plain 0644 data to satisfy rpmlint and
# brp-mangle-shebangs.
find %{buildroot}%{python3_sitelib}/wifite -name '*.py' -print0 \
    | xargs -0 -r sed -i '1{/^#!/d}'
find %{buildroot}%{python3_sitelib}/wifite -name '*.py' -print0 \
    | xargs -0 -r chmod 0644

# Shipped probable-password wordlist.
install -Dpm 0644 wordlist-top4800-probable.txt \
    %{buildroot}%{_datadir}/dict/wordlist-top4800-probable.txt

# Upstream installs the launcher into /usr/sbin (needs root for radio control).
install -d %{buildroot}%{_sbindir}
cat > %{buildroot}%{_sbindir}/wifite <<'EOF'
#!/usr/bin/python3
from wifite import __main__
__main__.entry_point()
EOF
chmod 0755 %{buildroot}%{_sbindir}/wifite

%files
%license LICENSE
%doc README.md
%{python3_sitelib}/wifite
%{_sbindir}/wifite
%{_datadir}/dict/wordlist-top4800-probable.txt

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 2.2.5-1
- Initial crosscut package of wifite 2.2.5
