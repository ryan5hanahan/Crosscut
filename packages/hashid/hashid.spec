Name:           hashid
# Epoch 1: out-version fedora-obsolete-packages (Obsoletes hashid < ...); keeps it across dnf update
Epoch:          1
Version:        3.1.4
Release:        1%{?dist}
Summary:        Identify the different types of hashes used to encrypt data

License:        GPL-3.0-or-later
URL:            https://github.com/psypanda/hashID
Source0:        https://github.com/psypanda/hashID/archive/refs/tags/v%{version}.tar.gz#/hashid-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3-devel

%description
hashID is a tool written in Python 3 which supports the identification of
over 220 unique hash types using regular expressions. It is able to identify
a single hash, parse a file or read multiple files in a directory and
identify the hashes within them.

%prep
%autosetup -n hashID-%{version}
# Installed as an importable module (run via the console_script entry point),
# so drop the script shebang rpmlint flags on the non-executable module.
sed -i '1{/^#!/d}' hashid.py

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files hashid
install -d %{buildroot}%{_mandir}/man7
install -p -m 0644 doc/man/hashid.7 %{buildroot}%{_mandir}/man7/hashid.7

%files -f %{pyproject_files}
%license doc/LICENSE
%doc README.rst doc/CHANGELOG
%{_bindir}/hashid
%{_mandir}/man7/hashid.7*

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 3.1.4-1
- Initial crosscut package of hashid 3.1.4 (upstream psypanda/hashID)
