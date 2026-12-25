# Single-file Python script (Didier Stevens) plus its companion .library of
# format strings. The script looks for <progname>.library beside itself, so we
# ship both under the datadir and exec via a wrapper. Stdlib only.
%global __brp_python_bytecompile %{nil}
%global cmd format-bytes.py

Name:           format-bytes-py
Version:        0.0.13
Release:        1%{?dist}
Summary:        Parse and annotate the byte structure of a file using format strings

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/programs/format-bytes/
Source0:        https://didierstevens.com/files/software/format-bytes_V0_0_13.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
format-bytes.py dissects the byte structure of a file (or input) according to
Python struct-style format strings, printing the parsed fields. Reusable format
definitions can be stored in a companion .library file. Useful for reverse
engineering binary file and protocol formats.

%prep
%autosetup -c -n %{name}-%{version}

%build
# Nothing to build: run-from-source Python script.

%install
install -d %{buildroot}%{_datadir}/%{name}
sed "1{/^#!/d}" format-bytes.py > %{buildroot}%{_datadir}/%{name}/format-bytes.py
install -p -m 0644 format-bytes.library %{buildroot}%{_datadir}/%{name}/format-bytes.library
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{cmd} <<EOF
#!/bin/sh
exec %{__python3} %{_datadir}/%{name}/format-bytes.py "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{cmd}

%files
%{_datadir}/%{name}/
%{_bindir}/%{cmd}

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.0.13-1
- Initial package (single-file public-domain Python script + .library)
