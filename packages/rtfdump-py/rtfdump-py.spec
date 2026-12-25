# Single-file Python script (Didier Stevens). Installed directly to the bindir
# with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd rtfdump.py

Name:           rtfdump-py
Version:        0.0.15
Release:        1%{?dist}
Summary:        Analyse RTF documents and extract embedded objects

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/2018/12/10/update-rtfdump-py-version-0-0-9/
Source0:        https://didierstevens.com/files/software/rtfdump_V0_0_15.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
rtfdump.py analyses RTF documents by parsing their group/control-word structure
and listing items, letting you select, decode and dump embedded objects and
hex-encoded data. It is a core tool for dissecting malicious RTF files.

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
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 0.0.15-1
- Initial package (single-file public-domain Python script)
