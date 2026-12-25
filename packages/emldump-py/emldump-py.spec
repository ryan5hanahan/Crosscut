# Single-file Python script (Didier Stevens). Installed directly to the bindir
# with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd emldump.py

Name:           emldump-py
Version:        0.0.16
Release:        1%{?dist}
Summary:        Analyse MIME e-mail (.eml) files and extract their parts

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/programs/emldump/
Source0:        https://didierstevens.com/files/software/emldump_V0_0_16.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
emldump.py analyses MIME e-mail files (.eml): it lists the MIME parts of a
message and lets you select, decode and dump individual parts (attachments,
embedded objects) for triage of phishing and malware-bearing e-mail.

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
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 0.0.16-1
- Initial package (single-file public-domain Python script)
