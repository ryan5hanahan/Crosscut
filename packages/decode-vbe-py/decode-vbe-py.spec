# Single-file Python script (Didier Stevens). Installed directly to the bindir
# with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd decode-vbe.py

Name:           decode-vbe-py
Version:        0.0.2
Release:        1%{?dist}
Summary:        Decode Microsoft encoded VBScript (VBE) scripts

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/2016/03/29/decoding-vbe/
Source0:        https://didierstevens.com/files/software/decode-vbe_V0_0_2.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
decode-vbe.py decodes Microsoft encoded VBScript (.vbe) files back to readable
VBScript source. Encoded VBScript is frequently used by malware and malicious
documents to obfuscate script payloads.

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
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 0.0.2-1
- Initial package (single-file public-domain Python script)
