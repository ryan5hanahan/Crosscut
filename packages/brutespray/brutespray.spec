Name:           brutespray
Version:        2.7.9
Release:        1%{?dist}
Summary:        Brute-force network service credentials from scan output

License:        MIT
URL:            https://github.com/x90skysn3k/brutespray
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.26

%global debug_package %{nil}

%description
brutespray takes the output of a network scan (for example nmap GNMAP/XML or
a plain host:port list) and automatically brute-forces credentials against the
discovered services such as SSH, FTP, Telnet, SMB, RDP, VNC and databases,
drawing usernames and passwords from built-in or user-supplied wordlists.

%prep
%autosetup -n %{name}-%{version}

%build
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
# Output to a distinct name: the module has a 'brutespray/' subdirectory, so
# -o brutespray would resolve to that directory instead of a binary.
go build ${GOFLAGS} -ldflags "-s -w" -o %{name}.bin .

%install
install -Dpm 0755 %{name}.bin %{buildroot}%{_bindir}/%{name}

%check
# With no targets and a non-terminal stdin the tool prints usage and exits.
./%{name}.bin </dev/null 2>&1 | grep -qiE 'brutespray|usage'

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 2.7.9-1
- Initial crosscut package of brutespray v2.7.9
