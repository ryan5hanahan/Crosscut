Name:           mdk4
Version:        4.2
Release:        1%{?dist}
Summary:        Wi-Fi testing tool exploiting weaknesses in the 802.11 protocol

License:        GPL-2.0-or-later
URL:            https://github.com/aircrack-ng/mdk4
# Fetched from: %{url}/archive/refs/tags/%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  pkgconfig
BuildRequires:  libpcap-devel
BuildRequires:  libnl3-devel

%description
mdk4 is a Wi-Fi testing tool that exploits weaknesses in the IEEE 802.11
protocol. It can perform beacon flooding, authentication and deauthentication
denial-of-service attacks, probe and SSID brute forcing and other wireless
stress tests. Requires a wireless adapter capable of monitor mode and frame
injection at runtime.

%prep
%autosetup -n %{name}-%{version}

%build
# common.mak uses CFLAGS ?= and then appends the libnl/revision flags it needs,
# so exporting CFLAGS (not overriding on the command line) keeps those appends.
export CFLAGS="%{build_cflags} -Wno-error=implicit-int -Wno-error=implicit-function-declaration -Wno-error=incompatible-pointer-types -fcommon -std=gnu17"
export LDFLAGS="%{build_ldflags}"
make %{?_smp_mflags} CC="%{__cc}"

%install
install -Dpm 0755 src/mdk4 %{buildroot}%{_sbindir}/mdk4
install -Dpm 0644 man/mdk4.2 %{buildroot}%{_mandir}/man8/mdk4.8

%check
# Needs a monitor-mode Wi-Fi adapter to run; verify the binary built.
test -x src/mdk4 && head -c 4 src/mdk4 | grep -q ELF

%files
%license COPYING
%doc README.md CHANGELOG AUTHORS
%{_sbindir}/mdk4
%{_mandir}/man8/mdk4.8*

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 4.2-1
- Initial crosscut package of mdk4 4.2
