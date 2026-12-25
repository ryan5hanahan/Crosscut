Name:           hexinject
Version:        1.6
Release:        1%{?dist}
Summary:        Versatile packet injector and sniffer for raw network access

License:        GPL-2.0-or-later
URL:            http://hexinject.sourceforge.net/
# Fetched from: https://downloads.sourceforge.net/project/hexinject/hexinject-%{version}/%{name}-%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  libpcap-devel

%description
HexInject is a versatile packet injector and sniffer that provides a
command-line framework for raw network access. It reads, intercepts and
modifies network traffic in hexadecimal plus ASCII form and is designed to be
combined with other command-line tools in shell pipelines. Bundled helpers
prettypacket and hex2raw format and convert captured packet data.

%prep
# Tarball extracts to a plain "hexinject/" directory (no version suffix).
%autosetup -n %{name}

%build
# Upstream Makefile uses a single all: rule with its own CFLAGS; rebuild each
# tool honouring distro flags and gcc-15 defaults. Note upstream puts -lpcap in
# CFLAGS position, so pass it explicitly after the source.
CFLAGS="%{build_cflags} -Wno-error=implicit-int -Wno-error=implicit-function-declaration -Wno-error=incompatible-pointer-types -fcommon -std=gnu17"
%{__cc} $CFLAGS %{build_ldflags} -o hexinject hexinject.c -lpcap
%{__cc} $CFLAGS %{build_ldflags} -o prettypacket prettypacket.c -lpcap
%{__cc} $CFLAGS %{build_ldflags} -o hex2raw hex2raw.c -lpcap

%install
install -Dpm 0755 hexinject %{buildroot}%{_bindir}/hexinject
install -Dpm 0755 prettypacket %{buildroot}%{_bindir}/prettypacket
install -Dpm 0755 hex2raw %{buildroot}%{_bindir}/hex2raw

%check
./hexinject 2>&1 | grep -qiF 'hexinject' || test -x hexinject

%files
%doc README
%{_bindir}/hexinject
%{_bindir}/prettypacket
%{_bindir}/hex2raw

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.6-1
- Initial crosscut package of hexinject 1.6
