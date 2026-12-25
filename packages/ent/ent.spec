# fourmilab ent: a handful of plain C files with a trivial Makefile. We compile
# the sources directly with the distro hardened/optimized flags. The upstream
# zip has no top-level directory and no semantic version; we track it by its
# release date ("January 28th, 2008" per ent.c UPDATE).
%global debug_package %{nil}

Name:           ent
Version:        20080128
Release:        1%{?dist}
Summary:        Pseudorandom number sequence test (entropy and randomness metrics)

License:        LicenseRef-Fedora-Public-Domain
URL:            https://www.fourmilab.ch/random/
Source0:        https://www.fourmilab.ch/random/random.zip#/%{name}-%{version}.zip

BuildRequires:  gcc
BuildRequires:  unzip

%description
ent applies a battery of statistical tests to a stream of bytes and reports
entropy, chi-square, arithmetic mean, Monte-Carlo pi estimate and the serial
correlation coefficient. It is widely used to evaluate the quality of
pseudorandom generators and to detect encrypted or compressed data.

%prep
%autosetup -c -n %{name}-%{version}

%build
gcc %{optflags} %{build_ldflags} \
    -Wno-error=implicit-int -Wno-error=implicit-function-declaration \
    -Wno-error=incompatible-pointer-types -fcommon -std=gnu17 \
    ent.c iso8859.c randtest.c chisq.c -lm -o ent

%install
install -Dpm 0755 ent %{buildroot}%{_bindir}/ent

%files
%doc ent.html
%{_bindir}/ent

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 20080128-1
- Initial package (fourmilab ent, built from source with distro flags)
