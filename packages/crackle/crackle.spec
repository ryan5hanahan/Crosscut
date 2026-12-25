Name:           crackle
Version:        0.1
Release:        1%{?dist}
Summary:        Crack and decrypt Bluetooth Low Energy (BLE) encryption

License:        BSD-2-Clause
URL:            https://github.com/mikeryan/crackle
# Fetched from: %{url}/archive/refs/tags/%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  libpcap-devel

%description
crackle exploits a flaw in the Bluetooth Low Energy pairing process that allows
an attacker to guess or very quickly brute force the Temporary Key. With the
TK, crackle can derive the keys used to encrypt a BLE session and decrypt a
captured pcap of a connection.

%prep
%autosetup -n %{name}-%{version}

%build
# Upstream Makefile sets -Werror; override CFLAGS to honour distro flags and
# tolerate gcc-15 defaults.
make %{?_smp_mflags} CC="%{__cc}" \
    CFLAGS="%{build_cflags} -Wno-error=implicit-int -Wno-error=implicit-function-declaration -Wno-error=incompatible-pointer-types -fcommon -std=gnu17"

%install
install -Dpm 0755 %{name} %{buildroot}%{_bindir}/%{name}

%check
./%{name} 2>&1 | grep -qiF 'crackle'

%files
%license COPYING
%doc README AUTHORS
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.1-1
- Initial crosscut package of crackle 0.1
