Name:           ccrypt
Version:        1.11
Release:        1%{?dist}
Summary:        Secure encryption and decryption of files and streams

License:        GPL-2.0-or-later
URL:            https://ccrypt.sourceforge.net/
Source0:        https://ccrypt.sourceforge.net/download/%{version}/%{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make

%description
ccrypt is a utility for encrypting and decrypting files and streams using the
Rijndael (AES) cipher in 256-bit mode. It is intended as a replacement for the
standard Unix crypt utility and ships ccrypt along with the ccat and ccguess
helpers.

%prep
%autosetup

%build
%configure
%make_build

%install
%make_install

%find_lang %{name}

%files -f %{name}.lang
%license COPYING
%doc README AUTHORS NEWS
%{_bindir}/cc*
%{_mandir}/man1/*

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.11-1
- Initial crosscut package of ccrypt 1.11
