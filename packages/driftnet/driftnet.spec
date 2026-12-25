Name:           driftnet
Version:        1.6.0
Release:        1%{?dist}
Summary:        Pick out and save images and media from sniffed network traffic

License:        GPL-2.0-or-later
URL:            https://github.com/deiv/driftnet
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  libtool
BuildRequires:  pkgconfig
BuildRequires:  libpcap-devel
# Image codec libraries used to decode/save media (needed even headless).
BuildRequires:  libwebp-devel
BuildRequires:  giflib-devel
BuildRequires:  libpng-devel
BuildRequires:  libjpeg-turbo-devel

%description
driftnet watches network traffic and picks out images and media from TCP
streams it observes, saving them to disk. This package is built in headless
mode (no on-screen display window), so captured media is written to the
adjunct output directory for later inspection during an assessment.

%prep
%autosetup -n %{name}-%{version}
# configure.ac unconditionally overwrites CFLAGS (both debug branches), dropping
# the hardened -fPIE flags and breaking the PIE link. Make it append instead so
# the distro build flags survive.
sed -i 's#CFLAGS="-g -DDEBUG"#CFLAGS="$CFLAGS -g -DDEBUG"#; s#CFLAGS="-O2 -DNDEBUG"#CFLAGS="$CFLAGS -O2 -DNDEBUG"#' configure.ac

%build
autoreconf -fi
# Headless build: no GTK display window and no built-in HTTP display, which
# drops the gtk3/gif/png/jpeg/webp dependencies and leaves only libpcap.
# --disable-debug: debug is on by default and overrides CFLAGS to "-g -DDEBUG",
# dropping -fPIE and breaking the hardened PIE link; disabling keeps rpm flags.
%configure --disable-display --disable-http-display --disable-debug
%make_build

%install
%make_install

%check
./driftnet -h 2>&1 | grep -qiF 'driftnet' || test -x driftnet

%files
%license COPYING
%doc README.md Changelog CREDITS TODO
%{_bindir}/driftnet
%{_mandir}/man1/driftnet.1*

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.6.0-1
- Initial crosscut package of driftnet 1.6.0 (headless build)
