Name:           evilginx
Version:        3.3.0
Release:        1%{?dist}
Summary:        Standalone man-in-the-middle attack framework for phishing login credentials

License:        BSD-3-Clause
URL:            https://github.com/kgretzky/evilginx2
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.22

%global debug_package %{nil}

%description
Evilginx is a standalone man-in-the-middle attack framework used for phishing
login credentials along with session cookies, allowing bypass of 2-factor
authentication. It implements its own HTTP and DNS server. The upstream source
is vendored, so the build is fully offline.

Ship phishlet and redirector templates under %{_datadir}/%{name}; run with
"evilginx -p %{_datadir}/%{name}/phishlets -t %{_datadir}/%{name}/redirectors".

%prep
%autosetup -n evilginx2-%{version}

%build
export GOFLAGS="-mod=vendor -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o %{name} .

%install
install -Dpm 0755 %{name} %{buildroot}%{_bindir}/%{name}
# Runtime data: phishlet and redirector templates.
install -d %{buildroot}%{_datadir}/%{name}
cp -a phishlets %{buildroot}%{_datadir}/%{name}/phishlets
cp -a redirectors %{buildroot}%{_datadir}/%{name}/redirectors

%check
./%{name} -v 2>&1 | grep -qF '%{version}'

%files
%license LICENSE
%doc README.md CHANGELOG
%{_bindir}/%{name}
%{_datadir}/%{name}/

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 3.3.0-1
- Initial package of evilginx v3.3.0 (vendored, offline build)
