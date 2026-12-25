Name:           xortool
Version:        1.1.0
Release:        1%{?dist}
Summary:        Analyze multi-byte XOR ciphers (guess key length and key)

License:        MIT
URL:            https://github.com/hellman/xortool
Source0:        https://github.com/hellman/xortool/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  python3-devel

%description
xortool helps analyze data encrypted with a repeating multi-byte XOR key. It
guesses the key length from byte frequency analysis, then recovers the most
probable key and decrypts the data. Ships the xortool and xortool-xor
commands.

%prep
%autosetup -n %{name}-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files xortool

%files -f %{pyproject_files}
%doc README.md
%{_bindir}/xortool
%{_bindir}/xortool-xor

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.1.0-1
- Initial crosscut package of xortool 1.1.0
