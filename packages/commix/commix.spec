# commix is a run-from-source app: the suite is run from a checkout (its own
# setup.py comments say so) and uses only the standard library plus its bundled
# data. We ship the tree under %{_datadir} and exec commix.py via a wrapper.
%global __brp_python_bytecompile %{nil}
%global __brp_mangle_shebangs %{nil}

Name:           commix
Version:        4.2
Release:        1%{?dist}
Summary:        Automated all-in-one OS command injection and exploitation tool

License:        GPL-3.0-or-later
URL:            https://github.com/commixproject/commix
Source0:        https://github.com/commixproject/commix/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       python3

%description
commix is an automated tool that detects and exploits OS command injection
vulnerabilities (its name is short for command injection exploiter). It runs
from source and relies only on the Python standard library.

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
(cd %{buildroot}%{_datadir}/%{name} && rm -f LICENSE.txt README.md)
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{name} <<EOF
#!/bin/sh
exec %{__python3} %{_datadir}/%{name}/commix.py "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{name}

%files
%license LICENSE.txt
%doc README.md
%{_datadir}/%{name}/
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 4.2-1
- Initial package (run-from-source, datadir + wrapper)
