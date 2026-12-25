Name:           shellnoob
Version:        2.1
Release:        1%{?dist}
Summary:        Toolkit to write, convert and debug shellcode

License:        MIT
URL:            https://github.com/reyammer/shellnoob
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3-devel
Requires:       python3

%description
shellnoob is a shellcode-writing toolkit that converts between many shellcode
representations (raw bytes, hex, C, Python, assembly and ELF), assembles and
disassembles snippets, and helps with the repetitive parts of developing and
debugging shellcode.

%prep
%autosetup -n %{name}-%{version}
# Pin the interpreter to python3 (upstream shebang is the ambiguous 'python').
sed -i '1s|.*|#!%{__python3}|' shellnoob.py

%install
install -Dpm 0755 shellnoob.py %{buildroot}%{_bindir}/shellnoob

%check
%{__python3} -m py_compile shellnoob.py

%files
%license COPYRIGHT
%doc README.md
%{_bindir}/shellnoob

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 2.1-1
- Initial crosscut package of shellnoob v2.1
