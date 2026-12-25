Name:           fcrackzip
Version:        1.0
Release:        1%{?dist}
Summary:        Password cracker for encrypted ZIP archives

License:        GPL-2.0-or-later
URL:            http://oldhome.schmorp.de/marc/fcrackzip.html
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: http://oldhome.schmorp.de/marc/data/fcrackzip-%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  autoconf
BuildRequires:  automake
# gencrack.pl regenerates the crack tables at build time when perl is present.
BuildRequires:  perl-interpreter

%description
fcrackzip is a fast password cracker for ZIP archives that are protected with
the traditional PKWARE encryption. It supports dictionary attacks and
brute-force attacks over a configurable character set, and can use the CRC
check for a fast known-plaintext style validation.

%prep
%autosetup -n %{name}-%{version}
# The 2003-era tree uses strict 'gnits' automake rules and a configure that
# predates aarch64; relax to 'foreign' and regenerate so config.sub is current.
sed -i 's/\<gnits\>/foreign/' Makefile.am
autoreconf -fi

%build
# 2003-era C with implicit-int declarations that gcc 14+ rejects by default;
# demote those legacy diagnostics back to warnings.
%configure CFLAGS="%{optflags} -std=gnu17 -Wno-error=implicit-int -Wno-error=implicit-function-declaration -Wno-error=incompatible-pointer-types"
%make_build

%install
%make_install
# Upstream also installs a 'zipinfo' binary that collides with Info-ZIP's
# zipinfo (from the unzip package); drop it as other distributions do.
rm -f %{buildroot}%{_bindir}/zipinfo

%check
./fcrackzip --help 2>&1 | grep -qiE 'fcrackzip|usage'

%files
%license COPYING
%doc README NEWS fcrackzip.txt
%{_bindir}/fcrackzip
%{_mandir}/man1/fcrackzip.1*

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.0-1
- Initial crosscut package of fcrackzip 1.0
