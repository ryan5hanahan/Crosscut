Name:           amass
Version:        5.1.3
Release:        1%{?dist}
Summary:        In-depth attack surface mapping and subdomain enumeration

License:        Apache-2.0
URL:            https://github.com/owasp-amass/amass
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.27

# Pure-Go binary: no useful debuginfo after linking, skip the empty subpackage.
%global debug_package %{nil}

%description
OWASP Amass performs network mapping of attack surfaces and external asset
discovery using open source information gathering and active reconnaissance
techniques (DNS, scraping, certificates, APIs and more).

%prep
%autosetup -n %{name}-%{version}

%build
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o %{name} ./cmd/amass

%install
install -Dpm 0755 %{name} %{buildroot}%{_bindir}/%{name}

%check
%{buildroot}%{_bindir}/%{name} -h 2>&1 | grep -qi amass

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 5.1.3-1
- Initial package of OWASP Amass v5.1.3
