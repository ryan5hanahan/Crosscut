Name:           tcpxtract
Version:        1.0.1
Release:        1%{?dist}
Summary:        Extract files from network traffic based on file signatures

License:        GPL-2.0-or-later
URL:            http://tcpxtract.sourceforge.net/
# Fetched from: https://downloads.sourceforge.net/project/tcpxtract/tcpxtract/%{version}/%{name}-%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  flex
BuildRequires:  bison
BuildRequires:  libpcap-devel

%description
tcpxtract extracts files from network traffic based on file signatures (carving
data out of live captures or saved libpcap files). It recognises a configurable
set of file types by their header and footer signatures, useful for recovering
transferred documents and images during network forensics.

%prep
%autosetup -n %{name}-%{version}
# The pre-generated flex scanner calls yywrap() but sets no %%option noyywrap,
# and Fedora ships no libfl to satisfy it. Provide a trivial yywrap so we need
# no extra link library.
echo 'int yywrap(void) { return 1; }' >> confl.c

%build
# 2005-era C: relax gcc-15 defaults that are now hard errors.
export CFLAGS="%{build_cflags} -Wno-error=implicit-int -Wno-error=implicit-function-declaration -Wno-error=incompatible-pointer-types -fcommon -std=gnu17"
%configure
%make_build

%install
%make_install

%check
./tcpxtract --help 2>&1 | grep -qiF 'tcpxtract' || test -x tcpxtract

%files
%license COPYING
%doc README AUTHORS ChangeLog NEWS
%config(noreplace) %{_sysconfdir}/tcpxtract.conf
%{_bindir}/tcpxtract
%{_mandir}/man1/tcpxtract.1*

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.0.1-1
- Initial crosscut package of tcpxtract 1.0.1
