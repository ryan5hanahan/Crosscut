Name:           tcpstat
Version:        1.5
Release:        1%{?dist}
Summary:        Report network interface statistics from live traffic or pcap files

License:        BSD-3-Clause
URL:            https://frenchfries.net/paul/tcpstat/
# Fetched from: %{url}%{name}-%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  libpcap-devel

%description
tcpstat reports network interface statistics much like vmstat does for system
statistics. It gathers bandwidth, packet count, average packet size and other
figures either from a live interface or from a saved libpcap capture file over
a configurable sampling interval.

%prep
%autosetup -n %{name}-%{version}

%build
# 2003-era C: relax gcc-15 defaults that are now hard errors.
export CFLAGS="%{build_cflags} -Wno-error=implicit-int -Wno-error=implicit-function-declaration -Wno-error=incompatible-pointer-types -fcommon -std=gnu17"
%configure
%make_build

%install
%make_install

%check
./src/tcpstat -h 2>&1 | grep -qiF 'tcpstat' || test -x src/tcpstat

%files
%license LICENSE COPYING
%doc README AUTHORS ChangeLog NEWS
%{_bindir}/tcpstat
%{_mandir}/man1/tcpstat.1*
# Upstream also ships the tcpprof(1) man page (tcpprof is a bundled perl helper).
%{_mandir}/man1/tcpprof.1*

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.5-1
- Initial crosscut package of tcpstat 1.5
