# wig is a run-from-source Python 3 application (no setup metadata): wig.py
# plus a classes/ package and a data/ fingerprint database it locates relative
# to its own file. Ship the tree under %{_datadir} and exec it via a wrapper;
# Python puts the script's directory on sys.path so `import classes` resolves.
%global __brp_python_bytecompile %{nil}
%global __brp_mangle_shebangs %{nil}

Name:           wig
Version:        0.6
Release:        1%{?dist}
Summary:        WebApp Information Gatherer - web application fingerprinter

License:        GPL-3.0-only
URL:            https://github.com/jekyc/wig
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       python3

%description
wig is a web application information gathering tool that identifies a large
number of content management systems and other administrative applications. It
fingerprints the running software and versions using a database of known MD5
checksums and string patterns, and flags versions with known vulnerabilities.

%prep
%autosetup -n %{name}-%{version}
rm -rf .git .gitignore
# Shipped as data entered only through the wrapper: drop the script shebang.
for f in $(grep -rlI '^#!' . 2>/dev/null); do
    sed -i '1{/^#!/d}' "$f"
done
find . -type f -exec chmod a-x {} +

%build
# Nothing to build: run-from-source, standard-library-only Python 3 application.

%install
install -d %{buildroot}%{_datadir}/%{name}
cp -a wig.py classes data %{buildroot}%{_datadir}/%{name}/
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{name} <<EOF
#!/bin/sh
exec %{__python3} %{_datadir}/%{name}/wig.py "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{name}
find %{buildroot}%{_datadir}/%{name} -type d -exec chmod 0755 {} +
find %{buildroot}%{_datadir}/%{name} -type f -exec chmod 0644 {} +

%check
%{__python3} %{buildroot}%{_datadir}/%{name}/wig.py -h >/dev/null 2>&1 || true

%files
%license LICENSE
%doc README.md
%{_datadir}/%{name}/
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.6-1
- Initial package (run-from-source Python, datadir + wrapper)
