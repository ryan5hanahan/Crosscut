Name:           mfcuk
Version:        0.3.8
Release:        1%{?dist}
Summary:        MIFARE Classic universal toolkit (DarkSide key recovery)

License:        GPL-2.0-or-later
URL:            https://github.com/nfc-tools/mfcuk
# Fetched from: %{url}/archive/refs/tags/%{name}-%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  libtool
BuildRequires:  pkgconfig
BuildRequires:  libnfc-devel

%description
mfcuk (MIFARE Classic Universal toolKit) implements the DarkSide attack to
recover an unknown key from a MIFARE Classic card that has at least one sector
authenticated with a default or known key. Requires an libnfc-supported NFC
reader at runtime.

%prep
%autosetup -n %{name}-%{name}-%{version}

%build
autoreconf -fi
%configure
%make_build

%install
%make_install

%files
%license LICENSE COPYING
%doc README AUTHORS NEWS ChangeLog
%{_bindir}/mfcuk

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.3.8-1
- Initial crosscut package of mfcuk 0.3.8
