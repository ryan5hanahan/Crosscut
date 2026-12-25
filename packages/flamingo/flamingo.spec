Name:           flamingo
Version:        0.0.23
Release:        1%{?dist}
Summary:        Captures credentials sprayed across the network by security scanners

License:        MIT
URL:            https://github.com/atredispartners/flamingo
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.27

%global debug_package %{nil}

%description
Flamingo captures credentials sprayed across the network by various
vulnerability scanners and by attackers. It stands up listeners for SSH, HTTP,
LDAP, DNS, FTP, SNMP and other protocols and records any authentication
attempts, useful for detecting scanning activity and misconfigured tools.

%prep
%autosetup -n %{name}-%{version}

%build
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w -X github.com/atredispartners/flamingo/cmd.Version=%{version}" -o %{name} .

%install
install -Dpm 0755 %{name} %{buildroot}%{_bindir}/%{name}

%check
./%{name} --help 2>&1 | grep -qF 'flamingo v%{version}'

%files
%license LICENSE
%doc README.md NOTICE
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.0.23-1
- Initial package of flamingo v0.0.23
