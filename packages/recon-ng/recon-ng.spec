# recon-ng is a run-from-source framework: its launchers (recon-ng, recon-cli,
# recon-web) import the in-tree `recon` package, so there is no clean install
# entry point. We ship the tree under %{_datadir} and exec the launchers via
# wrappers; the launcher's own directory lands on sys.path[0], so `import recon`
# resolves.
%global __brp_python_bytecompile %{nil}
%global __brp_mangle_shebangs %{nil}

Name:           recon-ng
Version:        5.1.2
Release:        1%{?dist}
Summary:        Modular web-based open-source reconnaissance framework

License:        GPL-3.0-only
URL:            https://github.com/lanmaster53/recon-ng
Source0:        https://github.com/lanmaster53/recon-ng/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       python3
# Core framework dependencies available in Fedora. Additional modules pull in
# pip-only packages (mechanize, flask-restful, flasgger, dicttoxml, unicodecsv,
# rq) that are not packaged for Fedora and must be installed separately if the
# corresponding modules are used.
Requires:       python3dist(pyyaml)
Requires:       python3dist(dnspython)
Requires:       python3dist(lxml)
Requires:       python3dist(requests)
Requires:       python3dist(flask)
Requires:       python3dist(xlsxwriter)

%description
Recon-ng is a full-featured reconnaissance framework designed to provide a
powerful environment to conduct open source web-based reconnaissance. It runs
from source and is driven by the recon-ng and recon-cli launchers.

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
for cmd in recon-ng recon-cli recon-web; do
cat > %{buildroot}%{_bindir}/$cmd <<EOF
#!/bin/sh
exec %{__python3} %{_datadir}/%{name}/$cmd "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/$cmd
done

%files
%license LICENSE
%doc README.md
%{_datadir}/%{name}/
%{_bindir}/recon-ng
%{_bindir}/recon-cli
%{_bindir}/recon-web

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 5.1.2-1
- Initial package (run-from-source, datadir + wrapper)
