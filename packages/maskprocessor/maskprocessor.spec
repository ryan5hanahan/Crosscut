Name:           maskprocessor
Version:        0.73
Release:        1%{?dist}
Summary:        High-performance word generator with a per-position character set

License:        MIT
URL:            https://github.com/hashcat/maskprocessor
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make

%description
maskprocessor (mp) is a high-performance word generator that builds words
from a configurable per-position character set (a mask). It is commonly used
to feed candidate passwords into cracking tools such as hashcat.

%prep
%autosetup -n %{name}-%{version}

%build
# Upstream Makefile hardcodes -m64/-m32 (x86-only) and cross toolchains; build
# the single source file directly with the distro's hardened flags instead.
gcc %{optflags} %{build_ldflags} -std=c99 -DLINUX src/mp.c -o mp

%install
install -Dpm 0755 mp %{buildroot}%{_bindir}/mp

%check
./mp --version 2>&1 | grep -qF '%{version}'

%files
%license LICENSE
%doc README.md CHANGES
%{_bindir}/mp

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.73-1
- Initial crosscut package of hashcat maskprocessor v0.73
