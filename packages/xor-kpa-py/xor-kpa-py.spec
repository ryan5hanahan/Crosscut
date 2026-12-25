# Single-file, stdlib-only Python script (Didier Stevens). We install it
# directly to the bindir with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd xor-kpa.py

Name:           xor-kpa-py
Version:        0.0.5
Release:        1%{?dist}
Summary:        XOR known-plaintext attack to recover XOR keys

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/programs/xor-kpa/
Source0:        https://didierstevens.com/files/software/xor-kpa_V0_0_5.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
xor-kpa.py performs a known-plaintext attack against XOR-encoded data: given
a crib of expected plaintext it recovers the XOR key and can decode the data.
It is commonly used to defeat simple XOR obfuscation in malware.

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
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.0.5-1
- Initial package (single-file public-domain Python script)
