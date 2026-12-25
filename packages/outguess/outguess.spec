# outguess uses an autotools build (autogen.sh -> autoreconf) and bundles its
# own patched jpeg-6b, so no external jpeg dependency. The bundled 1998-era C
# needs the gcc-15 legacy-C relaxations to compile.
%global optflags %{optflags} -Wno-error=implicit-int -Wno-error=implicit-function-declaration -Wno-error=incompatible-pointer-types -fcommon -std=gnu17

Name:           outguess
Version:        0.4
Release:        1%{?dist}
Summary:        Universal steganographic tool for hiding data in redundant image bits

License:        BSD-4-Clause
URL:            https://github.com/resurrecting-open-source-projects/outguess
Source0:        https://github.com/resurrecting-open-source-projects/outguess/archive/refs/tags/%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  libtool

%description
OutGuess is a universal steganographic tool that hides information inside the
redundant bits of data sources such as JPEG images. It preserves statistics
that would otherwise reveal the presence of hidden data, making the embedded
message harder to detect.

%prep
%autosetup -n %{name}-%{version}

%build
autoreconf -fi
%configure --with-generic-jconfig
%make_build

%install
%make_install

%files
%license LICENSE
%doc README.md NEWS ChangeLog
%{_bindir}/outguess
%{_bindir}/histogram
%{_bindir}/seek_script
%{_mandir}/man1/outguess.1*
%{_mandir}/man1/seek_script.1*

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.4-1
- Initial crosscut package of outguess 0.4
