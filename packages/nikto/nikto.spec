Name:           nikto
Version:        2.6.1
Release:        1%{?dist}
Summary:        Web server scanner for dangerous files and misconfigurations

# Nikto's own code is GPLv2; bundled LibWhisker (LW2.pm) is GPLv2 as well.
License:        GPL-2.0-only
URL:            https://github.com/sullo/nikto
Source0:        https://github.com/sullo/nikto/archive/refs/tags/%{version}.tar.gz#/nikto-%{version}.tar.gz
BuildArch:      noarch

# Pure-Perl app run from its own tree; no compilation.
BuildRequires:  perl-interpreter
Requires:       perl-interpreter
# Non-core modules the scanner and bundled LibWhisker pull in at runtime.
Requires:       perl(XML::Writer)
Requires:       perl(Net::SSLeay)
Requires:       perl(JSON::PP)
Requires:       perl(Time::Piece)
Requires:       perl(FindBin)
Requires:       perl(Net::hostent)

# This is a Perl tree, not a compiled artifact.
%global debug_package %{nil}

%description
Nikto is an open-source web server scanner which performs comprehensive tests
against web servers for multiple items, including over 6700 potentially
dangerous files and programs, checks for outdated versions of over 1250
servers, and version-specific problems on over 270 servers.

%prep
%autosetup -n nikto-%{version}
# Fedora ships a fixed perl interpreter path, not env(1).
sed -i '1s|^#!/usr/bin/env perl|#!/usr/bin/perl|' program/nikto.pl

%build
# Nothing to build.

%install
# Install the program tree verbatim; nikto.pl locates its plugins/databases
# relative to its own real path (FindBin::RealBin), so the /usr/bin symlink
# resolves back here and auto-detection just works.
install -d %{buildroot}%{_datadir}/nikto
cp -a program/. %{buildroot}%{_datadir}/nikto/
chmod 0755 %{buildroot}%{_datadir}/nikto/nikto.pl
# Build-time marker upstream ships; not wanted in the package.
rm -f %{buildroot}%{_datadir}/nikto/.timestamp

install -d %{buildroot}%{_bindir}
ln -s %{_datadir}/nikto/nikto.pl %{buildroot}%{_bindir}/nikto

install -d %{buildroot}%{_mandir}/man1
install -p -m 0644 documentation/nikto.1 %{buildroot}%{_mandir}/man1/nikto.1

%files
%license COPYING COPYING.LibWhisker
%doc README.md
%{_datadir}/nikto
%{_bindir}/nikto
%{_mandir}/man1/nikto.1*

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 2.6.1-1
- Initial crosscut package of nikto 2.6.1 (upstream sullo/nikto)
