Name:           chisel
Version:        1.13.1
Release:        1%{?dist}
Summary:        Fast TCP/UDP tunnel transported over HTTP for pivoting

License:        MIT
URL:            https://github.com/jpillora/chisel
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.26

%global debug_package %{nil}

%description
chisel is a fast TCP/UDP tunnel transported over HTTP and secured via SSH.
A single executable acts as both client and server, useful for passing through
firewalls and for pivoting during assessments.

%prep
%autosetup -n %{name}-%{version}

%build
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w -X github.com/jpillora/chisel/share.BuildVersion=%{version}" -o %{name} .

%install
install -Dpm 0755 %{name} %{buildroot}%{_bindir}/%{name}

%check
./%{name} --version 2>&1 | grep -qF '%{version}'

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.13.1-1
- Initial package of chisel v1.13.1
