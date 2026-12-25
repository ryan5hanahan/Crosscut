Name:           eapmd5pass
Version:        1.5
Release:        1%{?dist}
Summary:        Offline dictionary attack against EAP-MD5 authentication

License:        BSD-2-Clause
URL:            https://github.com/joswr1ght/eapmd5pass
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  libpcap-devel
BuildRequires:  openssl-devel

%description
eapmd5pass recovers the password from an EAP-MD5 exchange by performing an
offline dictionary attack. It can read EAP-MD5 authentication data live from a
wired or wireless interface or from a libpcap capture file.

%prep
%autosetup -n %{name}-%{version}

%build
# Upstream Makefile hardcodes its own CFLAGS; override to honour the distro
# build flags and gcc-15 defaults.
make %{?_smp_mflags} CC="%{__cc}" \
    CFLAGS="%{build_cflags} -Wno-error=implicit-int -Wno-error=implicit-function-declaration -Wno-error=incompatible-pointer-types -fcommon -std=gnu17"

%install
install -Dpm 0755 %{name} %{buildroot}%{_bindir}/%{name}

%check
# No network/hardware needed: usage banner prints the program name.
./%{name} 2>&1 | grep -qiE 'eapmd5pass|usage'

%files
%license LICENSE COPYING
%doc README
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.5-1
- Initial crosscut package of eapmd5pass 1.5
