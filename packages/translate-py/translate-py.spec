# Single-file, stdlib-only Python script (Didier Stevens). We install it
# directly to the bindir with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd translate.py

Name:           translate-py
Version:        2.5.12
Release:        1%{?dist}
Summary:        Transform the bytes of a file with a Python expression

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/programs/translate/
Source0:        https://didierstevens.com/files/software/translate_v2_5_12.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
translate.py applies a user-supplied Python expression to every byte (or to
the whole content) of a file, enabling arbitrary byte transformations such as
XOR, ROT, add/subtract and more for decoding obfuscated data.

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
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 2.5.12-1
- Initial package (single-file public-domain Python script)
