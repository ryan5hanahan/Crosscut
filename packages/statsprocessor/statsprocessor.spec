Name:           statsprocessor
Version:        0.11
Release:        1%{?dist}
Summary:        Word generator based on per-position Markov-chain statistics

License:        MIT
URL:            https://github.com/hashcat/statsprocessor
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make

%description
statsprocessor (sp) is a word generator that orders candidate words by their
likelihood using per-position Markov-chain statistics read from an hcstat
file. It is typically used to prioritise likely passwords for cracking tools.

%prep
%autosetup -n %{name}-%{version}

%build
# Upstream Makefile hardcodes -m64/-m32 (x86-only) and cross toolchains; build
# the single source file directly with the distro's hardened flags instead.
gcc %{optflags} %{build_ldflags} -std=c99 -DLINUX src/sp.c -o sp

%install
install -Dpm 0755 sp %{buildroot}%{_bindir}/sp
install -Dpm 0644 hashcat.hcstat %{buildroot}%{_datadir}/%{name}/hashcat.hcstat

%check
# sp prints its version as "v0.011" (VERSION_BIN/1000) and returns non-zero
# from the version path, so match the printed string through a pipe.
./sp --version 2>&1 | grep -qiF 'v0.011'

%files
%license LICENSE
%doc README.md CHANGES
%{_bindir}/sp
%dir %{_datadir}/%{name}
%{_datadir}/%{name}/hashcat.hcstat

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.11-1
- Initial crosscut package of hashcat statsprocessor v0.11
