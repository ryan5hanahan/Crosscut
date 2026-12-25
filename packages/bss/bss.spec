%global commit ac582a7681afc8d0087697073e47bf2f25c3f679

Name:           bss
Version:        0.6
Release:        1%{?dist}
Summary:        Bluetooth Stack Smasher - L2CAP layer fuzzer

License:        GPL-2.0-or-later
URL:            https://github.com/joswr1ght/bss
# Snapshot of commit %{commit}; upstream publishes no release tarballs.
# Fetched from: %{url}/archive/%{commit}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  bluez-libs-devel

%description
bss (Bluetooth Stack Smasher) is an L2CAP layer fuzzer that sends malformed
Bluetooth packets to a target device to probe for flaws in its Bluetooth
stack. Requires a local Bluetooth adapter at runtime.

%prep
%autosetup -n %{name}-%{commit}

%build
make %{?_smp_mflags} CC="%{__cc}" \
    CFLAGS="%{build_cflags} -Wno-error=implicit-int -Wno-error=implicit-function-declaration -Wno-error=incompatible-pointer-types -fcommon -std=gnu17"

%install
install -Dpm 0755 bss %{buildroot}%{_bindir}/bss

%check
# Needs a Bluetooth adapter to run; verify the binary built as a valid ELF.
test -x bss && head -c 4 bss | grep -q ELF

%files
%license COPYING
%doc README.md AUTHOR BUGS CONTRIB TODO
%{_bindir}/bss

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.6-1
- Initial crosscut package of bss 0.6 (git snapshot)
