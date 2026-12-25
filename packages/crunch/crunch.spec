Name:           crunch
Version:        3.6
Release:        1%{?dist}
Summary:        Wordlist generator producing all combinations and permutations

License:        GPL-2.0-only
URL:            https://sourceforge.net/projects/crunch-wordlist/
Source0:        https://downloads.sourceforge.net/project/crunch-wordlist/crunch-wordlist/crunch-%{version}.tgz

BuildRequires:  gcc
BuildRequires:  make

%description
crunch is a wordlist generator that creates every combination and
permutation for a given character set. Output can be written to a file,
another program, or standard output.

%prep
%setup -q

%build
# Upstream Makefile wraps install in sudo and hardcodes flags; build the one
# source file directly with the distro's optimized/hardened flags instead.
gcc %{optflags} %{build_ldflags} -pthread -std=c99 crunch.c -lm -o crunch

%install
install -Dpm 0755 crunch %{buildroot}%{_bindir}/crunch
install -Dpm 0644 charset.lst %{buildroot}%{_datadir}/%{name}/charset.lst
install -Dpm 0644 crunch.1 %{buildroot}%{_mandir}/man1/crunch.1

%files
%license COPYING
%{_bindir}/crunch
%dir %{_datadir}/%{name}
%{_datadir}/%{name}/charset.lst
%{_mandir}/man1/crunch.1*

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 3.6-1
- Initial crosscut package of crunch 3.6
