Name:           chaosreader
Version:        0.96
Release:        1%{?dist}
Summary:        Snarf session data (HTTP, FTP, telnet, ...) from tcpdump/snoop captures

License:        GPL-3.0-or-later
URL:            https://www.brendangregg.com/chaosreader.html
# Upstream is maintained at https://github.com/brendangregg/Chaosreader
# Fetched from: https://github.com/brendangregg/Chaosreader/archive/refs/tags/%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       perl-interpreter
Requires:       perl(Net::DNS::Packet)

%description
Chaosreader is an any-snarf program that extracts application-layer data from
tcpdump or snoop capture files. It reconstructs HTTP, FTP, telnet, SMTP, IRC
and other sessions, saving transferred files, replay programs and an HTML
index describing every session found in the capture.

%prep
%autosetup -n Chaosreader-%{version}

%build
# Single Perl script; nothing to compile.

%install
install -Dpm 0755 chaosreader %{buildroot}%{_bindir}/chaosreader

%check
head -1 chaosreader | grep -qF '/usr/bin/perl'

%files
%doc README.md
%{_bindir}/chaosreader

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.96-1
- Initial crosscut package of chaosreader 0.96
