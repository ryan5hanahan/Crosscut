Name:           sipcrack
Version:        0.2
Release:        1%{?dist}
Summary:        Sniff and crack SIP (VoIP) digest authentication logins

License:        BSD-3-Clause
URL:            https://www.kali.org/tools/sipcrack/
# Pristine upstream source (Martin J. Muench 0.2), via the Debian mirror.
# Fetched from: http://deb.debian.org/debian/pool/main/s/sipcrack/sipcrack_%{version}.orig.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  openssl-devel
BuildRequires:  libpcap-devel

%description
sipcrack is a SIP login cracking suite. sipdump sniffs SIP digest
authentication exchanges from a live interface or a pcap capture and writes
them to a dump file, and sipcrack then performs a dictionary attack against
the captured authentication to recover the account password.

%prep
%autosetup -n %{name}-%{version}
# Keep debuginfo generation working: drop the upstream strip step and let rpm
# strip; flags are injected via FLAGS (compile) and LIBS (link).
sed -i '/strip sipcrack sipdump/d' Makefile

%build
make CC=gcc FLAGS="%{optflags}" LIBS="%{build_ldflags}"

%install
install -Dpm 0755 sipcrack %{buildroot}%{_bindir}/sipcrack
install -Dpm 0755 sipdump %{buildroot}%{_bindir}/sipdump

%check
./sipcrack 2>&1 | grep -qiE 'sipcrack|usage|version'

%files
%license LICENSE
%doc README CHANGELOG USAGE_EXAMPLES
%{_bindir}/sipcrack
%{_bindir}/sipdump

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.2-1
- Initial crosscut package of sipcrack 0.2
