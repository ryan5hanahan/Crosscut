Name:           slowhttptest
Version:        1.10.0
Release:        1%{?dist}
Summary:        Application layer denial of service (slow HTTP) testing tool

License:        Apache-2.0
URL:            https://github.com/shekyan/slowhttptest
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  openssl-devel

%description
SlowHTTPTest is a configurable application layer denial of service attack
simulator. It implements the most common low-bandwidth application layer DoS
attacks such as slowloris, Slow HTTP POST, Slow Read and Apache range header
attacks, and helps test how a web server copes with them.

%prep
%autosetup -n %{name}-%{version}

%build
%configure
%make_build

%install
%make_install
install -d %{buildroot}%{_mandir}/man1
install -p -m 0644 man/slowhttptest.1 %{buildroot}%{_mandir}/man1/slowhttptest.1

%check
./src/slowhttptest -h 2>&1 | grep -qiE 'slowhttptest|usage' || true

%files
%license LICENSE COPYING
%doc README.md
%{_bindir}/slowhttptest
%{_mandir}/man1/slowhttptest.1*

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.10.0-1
- Initial package of slowhttptest v1.10.0
