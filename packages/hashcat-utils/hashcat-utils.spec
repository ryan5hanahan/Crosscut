Name:           hashcat-utils
Version:        1.9
Release:        1%{?dist}
Summary:        Small standalone utilities that assist advanced password cracking

License:        MIT
URL:            https://github.com/hashcat/hashcat-utils
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
# Perl helper scripts (tmesis, seprule, ...) run via the perl interpreter.
Requires:       perl-interpreter

%description
hashcat-utils is a set of small, standalone utilities useful for advanced
password-cracking workflows: combinator, len, cutb, rli, splitlen, morph and
others. They are specialised tools that each perform one preparation or
filtering task on wordlists and rules.

The compiled utilities and perl helpers are installed under
%{_libexecdir}/hashcat-utils to keep their generic names out of the shared
bin directory, matching how other distributions ship this collection.

%prep
%autosetup -n %{name}-%{version}

%build
# The 'native' target compiles each utility from its own source with the
# compiler and flags taken from the environment, so pass the hardened flags.
# -std=gnu17: sources typedef 'bool' (combipow.c etc.), which collides with the
# C23 keyword that is gcc's current default.
make -C src native CC=gcc CFLAGS="%{optflags} -std=gnu17" LDFLAGS="%{build_ldflags}"

%install
libdir=%{buildroot}%{_libexecdir}/%{name}
install -d "$libdir"
# Compiled utilities land as *.bin; install each under its plain name.
for b in src/*.bin; do
    install -pm 0755 "$b" "$libdir/$(basename "$b" .bin)"
done
# Perl helpers ship as-is.
for p in src/*.pl; do
    install -pm 0755 "$p" "$libdir/$(basename "$p")"
done
# Record the installed payload for %%files.
( cd %{buildroot} && find .%{_libexecdir}/%{name} -mindepth 1 -printf '%{_libexecdir}/%{name}/%%P\n' ) > %{_builddir}/%{name}.filelist

%check
%{buildroot}%{_libexecdir}/%{name}/len 4 8 </dev/null >/dev/null

%files -f %{_builddir}/%{name}.filelist
%license LICENSE
%doc README.md CHANGES
%dir %{_libexecdir}/%{name}

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.9-1
- Initial crosscut package of hashcat-utils v1.9
