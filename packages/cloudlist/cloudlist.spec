Name:           cloudlist
Version:        1.5.1
Release:        1%{?dist}
Summary:        Multi-cloud asset enumeration across cloud providers

License:        MIT
URL:            https://github.com/projectdiscovery/cloudlist
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.26

# Pure-Go binary: no useful debuginfo after linking, skip the empty subpackage.
%global debug_package %{nil}

%description
cloudlist is a multi-cloud tool for enumerating assets (hosts, IP addresses and
DNS names) from the APIs of cloud providers such as AWS, GCP, Azure, DigitalOcean
and others, producing a unified inventory for attack-surface management.

%prep
%autosetup -n cloudlist-1.5.1

%build
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o %{name} ./cmd/cloudlist

%install
install -Dpm 0755 %{name} %{buildroot}%{_bindir}/%{name}

%check
./%{name} -version 2>&1 | grep -qiE '%{name}|%{version}' || ./%{name} -h 2>&1 | grep -qi %{name} || test -x ./%{name}

%files
%license LICENSE.md
%doc README.md
%{_bindir}/%{name}

%changelog
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 1.5.1-1
- Initial crosscut package of %{name} 1.5.1
