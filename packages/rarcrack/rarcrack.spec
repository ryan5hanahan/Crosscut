Name:           rarcrack
Version:        0.2
Release:        1%{?dist}
Summary:        Brute-force password cracker for RAR, ZIP and 7z archives

License:        GPL-2.0-or-later
URL:            https://sourceforge.net/projects/rarcrack/
# Pristine upstream source (SourceForge 0.2), via the Debian mirror.
# Fetched from: http://deb.debian.org/debian/pool/main/r/rarcrack/rarcrack_%{version}.orig.tar.bz2
Source0:        %{name}-%{version}.tar.bz2

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  libxml2-devel

%description
rarcrack is a simple brute-force password cracker for RAR, ZIP and 7z
archives. It recovers forgotten passwords by trying every combination over a
chosen character set and periodically saves its progress to an XML status
file so a long run can be resumed.

%prep
%autosetup -n %{name}-%{version}

%build
# Upstream Makefile hardcodes -O2 and no install prefix handling; compile the
# single source file directly with the distro's hardened flags and libxml2.
# This 2008-era C code uses legacy thread-callback prototypes that gcc 14+
# rejects by default; demote those diagnostics back to warnings.
gcc %{optflags} %{build_ldflags} -std=gnu17 \
    -Wno-error=incompatible-pointer-types -Wno-error=implicit-function-declaration \
    -Wno-error=implicit-int \
    -pthread rarcrack.c $(xml2-config --cflags --libs) -o rarcrack

%install
install -Dpm 0755 rarcrack %{buildroot}%{_bindir}/rarcrack

%check
./rarcrack 2>&1 | grep -qiE 'rarcrack|usage'

%files
%license LICENSE
%doc README RELEASE_NOTES CHANGELOG
%{_bindir}/rarcrack

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.2-1
- Initial crosscut package of rarcrack 0.2
