%global commit d3f4ff4941625169e0b2b2dfd434c8c90f5d56b5

Name:           asleap
Version:        2.3
Release:        1%{?dist}
Summary:        Recover weak LEAP and PPTP passwords from captured challenge/response

License:        GPL-2.0-only
URL:            https://github.com/joswr1ght/asleap
# Snapshot of commit %{commit}; upstream publishes no release tarballs.
# Fetched from: %{url}/archive/%{commit}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  libpcap-devel
BuildRequires:  openssl-devel
BuildRequires:  libxcrypt-devel

%description
asleap recovers weak LEAP (Lightweight Extensible Authentication Protocol) and
PPTP passwords. It can read directly from a live wireless interface in monitor
mode, from a libpcap capture file, or from an airodump-style capture, and
mounts a dictionary attack against the captured challenge/response. The bundled
genkeys tool builds the hashed dictionary files asleap uses.

%prep
%autosetup -n %{name}-%{commit}

%build
# Upstream links -lxcrypt, which no longer exists as a soname on Fedora; the
# setkey/encrypt and crypt routines live in libcrypt (from libxcrypt). Override
# LDLIBS to use -lcrypt and keep -lpcap/-lcrypto.
make %{?_smp_mflags} CC="%{__cc}" \
    LDLIBS="-lpcap -lcrypt -lcrypto" \
    CFLAGS="%{build_cflags} -D_LINUX -D_OPENSSL_MD4 -D_GNU_SOURCE -Wno-error=implicit-int -Wno-error=implicit-function-declaration -Wno-error=incompatible-pointer-types -fcommon -std=gnu17"

%install
install -Dpm 0755 asleap %{buildroot}%{_bindir}/asleap
install -Dpm 0755 genkeys %{buildroot}%{_bindir}/genkeys

%check
./asleap 2>&1 | grep -qiF 'asleap'

%files
%license COPYING
%doc README.md THANKS.md COMPILING.md
%{_bindir}/asleap
%{_bindir}/genkeys

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 2.3-1
- Initial crosscut package of asleap 2.3 (git snapshot)
