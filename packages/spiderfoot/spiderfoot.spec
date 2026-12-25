# spiderfoot is a run-from-source OSINT framework: sf.py (web UI / scanner) and
# sfcli.py import the in-tree `spiderfoot` package and `modules/`, so there is
# no clean install entry point. We ship the tree under %{_datadir} and exec the
# launchers via wrappers (the launcher directory lands on sys.path[0]).
%global __brp_python_bytecompile %{nil}
%global __brp_mangle_shebangs %{nil}

Name:           spiderfoot
Version:        4.0
Release:        1%{?dist}
Summary:        Automated OSINT collection and attack surface monitoring

License:        GPL-2.0-only
URL:            https://github.com/smicallef/spiderfoot
Source0:        https://github.com/smicallef/spiderfoot/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       python3
# Core dependencies available in Fedora. Several modules also need pip-only
# packages (adblockparser, cherrypy-cors, ipwhois, ipaddr, pygexf, PyPDF2,
# python-whois, secure, publicsuffixlist, python-docx, python-pptx) that are
# not packaged for Fedora and must be installed separately to use them.
Requires:       python3dist(dnspython)
Requires:       python3dist(beautifulsoup4)
Requires:       python3dist(lxml)
Requires:       python3dist(netaddr)
Requires:       python3dist(pysocks)
Requires:       python3dist(requests)
Requires:       python3dist(cherrypy)
Requires:       python3dist(mako)
Requires:       python3dist(cryptography)
Requires:       python3dist(networkx)
Requires:       python3dist(phonenumbers)
Requires:       python3dist(pyyaml)
Requires:       python3dist(openpyxl)
Requires:       python3dist(pyopenssl)
Requires:       python3dist(exifread)

%description
SpiderFoot is an open source intelligence (OSINT) automation tool. It
integrates with many data sources and uses a range of methods for data
analysis, making that data easy to navigate. It runs from source and is driven
by the sf (web UI and scanner) and sfcli (CLI) launchers.

%prep
%autosetup -n %{name}-%{version}

# Ship the upstream checkout as data entered only through the %{_bindir}
# wrapper(s): drop VCS metadata and strip the now-pointless python shebangs and
# exec bits so rpmlint does not flag every vendored module.
rm -rf .git .github .gitignore .gitattributes .dockerignore .pylintrc .git-blame-ignore-revs
find . -name .gitkeep -delete
for f in $(grep -rlI '^#!' . 2>/dev/null); do
    sed -i '1{/^#!/d}' "$f"
done
find . -type f -exec chmod a-x {} +

%build
# Nothing to build: run-from-source Python application.

%install
install -d %{buildroot}%{_datadir}/%{name}
cp -a . %{buildroot}%{_datadir}/%{name}/
# Drop the copies shipped separately via %%license/%%doc to avoid duplicates.
(cd %{buildroot}%{_datadir}/%{name} && rm -f LICENSE README.md)
install -d %{buildroot}%{_bindir}
# sf.py -> spiderfoot (web UI / scanner); sfcli.py -> spiderfoot-cli
cat > %{buildroot}%{_bindir}/%{name} <<EOF
#!/bin/sh
exec %{__python3} %{_datadir}/%{name}/sf.py "\$@"
EOF
cat > %{buildroot}%{_bindir}/%{name}-cli <<EOF
#!/bin/sh
exec %{__python3} %{_datadir}/%{name}/sfcli.py "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{name} %{buildroot}%{_bindir}/%{name}-cli

%files
%license LICENSE
%doc README.md
%{_datadir}/%{name}/
%{_bindir}/%{name}
%{_bindir}/%{name}-cli

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 4.0-1
- Initial package (run-from-source, datadir + wrapper)
