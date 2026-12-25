# Single C source file (Didier Stevens). Build it directly with the distro
# hardened/optimized flags; legacy-C relaxations keep gcc-15 from erroring on
# the old K&R-ish constructs.
%global debug_package %{nil}

Name:           xorstrings
Version:        0.0.1
Release:        1%{?dist}
Summary:        Find XOR, ROL and SHIFT encoded strings in a file

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/programs/xorsearch/
Source0:        https://didierstevens.com/files/software/XORStrings_V0_0_1.zip#/%{name}-%{version}.zip

BuildRequires:  gcc
BuildRequires:  unzip

%description
XORStrings searches a file for strings that have been encoded with XOR, ROL
(rotate left) or SHIFT operations across all possible keys, reporting how many
printable strings and characters each key yields. It helps spot the key used
to obfuscate strings in malware.

%prep
%autosetup -c -n %{name}-%{version}

%build
gcc %{optflags} %{build_ldflags} \
    -Wno-error=implicit-int -Wno-error=implicit-function-declaration \
    -Wno-error=incompatible-pointer-types -fcommon -std=gnu17 \
    XORStrings.c -o xorstrings

%install
install -Dpm 0755 xorstrings %{buildroot}%{_bindir}/xorstrings

%files
%{_bindir}/xorstrings

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.0.1-1
- Initial package (single public-domain C source, built with distro flags)
