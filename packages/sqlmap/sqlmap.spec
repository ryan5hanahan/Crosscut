# sqlmap is a run-from-source app: a checkout of self-contained Python that
# vendors all its dependencies under thirdparty/. There is no install entry
# point, so we ship the tree under %{_datadir} and exec it via a thin wrapper.
%global __brp_python_bytecompile %{nil}
%global __brp_mangle_shebangs %{nil}

Name:           sqlmap
Version:        1.10.12
Release:        1%{?dist}
Summary:        Automatic SQL injection detection and exploitation tool

License:        GPL-2.0-only
URL:            https://github.com/sqlmapproject/sqlmap
Source0:        https://github.com/sqlmapproject/sqlmap/archive/refs/tags/%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       python3

%description
sqlmap is an open source penetration testing tool that automates the process
of detecting and exploiting SQL injection flaws and taking over of database
servers. It ships its own bundled dependencies and runs from source.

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
cat > %{buildroot}%{_bindir}/%{name} <<EOF
#!/bin/sh
exec %{__python3} %{_datadir}/%{name}/sqlmap.py "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{name}

%files
%license LICENSE
%doc README.md
%{_datadir}/%{name}/
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.10.12-1
- Initial package (run-from-source, datadir + wrapper)
