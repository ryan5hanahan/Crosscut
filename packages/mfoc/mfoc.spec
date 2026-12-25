Name:           mfoc
Version:        0.10.7
Release:        1%{?dist}
Summary:        MIFARE Classic offline cracker

License:        GPL-2.0-or-later
URL:            https://github.com/nfc-tools/mfoc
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
mfoc is an implementation of the offline nested authentication attack against
MIFARE Classic cards. Given at least one known key, it recovers the remaining
keys of a card by exploiting weaknesses in the card's pseudo-random number
generator. Requires an libnfc-supported NFC reader at runtime.

%prep
%autosetup -n %{name}-%{name}-%{version}

%build
autoreconf -fi
%configure
%make_build

%install
%make_install

%files
%license COPYING
%doc README AUTHORS NEWS ChangeLog
%{_bindir}/mfoc
%{_mandir}/man1/mfoc.1*

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.10.7-1
- Initial crosscut package of mfoc 0.10.7
