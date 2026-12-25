# Single-file, stdlib-only Python script (Didier Stevens). We install it
# directly to the bindir with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd base64dump.py

Name:           base64dump-py
Version:        0.0.12
Release:        1%{?dist}
Summary:        Extract and decode Base64 (and other) encoded strings from a file

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/programs/base64dump/
Source0:        https://didierstevens.com/files/software/base64dump_V0_0_12.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
base64dump.py extracts and decodes strings encoded with Base64 and several
other encodings (base32, base64url, base85, hex, ...) found inside a file.
It can list candidate encoded blobs and dump the decoded payload for triage
of obfuscated malware and CTF artifacts.

%prep
%autosetup -c -n %{name}-%{version}

%build
# Nothing to build: run-from-source Python script.

%install
install -d %{buildroot}%{_bindir}
sed "1s|^#!.*|#!%{__python3}|" %{cmd} > %{buildroot}%{_bindir}/%{cmd}
chmod 0755 %{buildroot}%{_bindir}/%{cmd}

%files
%{_bindir}/%{cmd}

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.0.12-1
- Initial package (single-file public-domain Python script)
