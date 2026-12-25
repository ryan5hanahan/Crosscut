Name:           pompem
Version:        0.2.0
Release:        1%{?dist}
Summary:        Automate the search for exploits and vulnerabilities across databases

License:        GPL-3.0-or-later
URL:            https://github.com/rfunix/Pompem
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3-devel
Requires:       python3
Requires:       python3-requests

%description
Pompem is a tool that automates searching for exploits and vulnerabilities
across major databases such as Exploit-DB, 1337day, PacketStorm Security and
others, presenting consolidated results for a given set of keywords.

%prep
%autosetup -n Pompem-%{version}

%install
# Application package installed under a private data dir with a thin wrapper;
# running the entry point from there puts its 'core'/'common' packages on path.
appdir=%{buildroot}%{_datadir}/%{name}
install -d "$appdir"
cp -a core common pompem.py "$appdir/"
sed -i '1s|.*|#!%{__python3}|' "$appdir/pompem.py"
chmod 0755 "$appdir/pompem.py"

install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{name} <<EOF
#!/bin/sh
exec %{__python3} %{_datadir}/%{name}/pompem.py "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{name}

%check
%{__python3} -m py_compile pompem.py core/*.py common/*.py

%files
%doc README.markdown
%{_bindir}/%{name}
%{_datadir}/%{name}

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.2.0-1
- Initial crosscut package of Pompem v0.2.0
