Name:           webacoo
Version:        0.2.3
Release:        1%{?dist}
Summary:        Web backdoor cookie script-kit (stealthy PHP backdoor generator)

License:        GPL-3.0-or-later
URL:            https://github.com/anestisb/WeBaCoo
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       perl-interpreter
Requires:       perl(URI)
Requires:       perl(MIME::Base64)
Requires:       perl(IO::Socket::Socks)
Requires:       perl(Term::ANSIColor)

%description
WeBaCoo (Web Backdoor Cookie) is a web backdoor script-kit that generates and
operates a stealthy PHP backdoor. It uses HTTP response/request headers
(Cookie) to carry base64-encoded command output, evading common network and
server-side IDS/IPS inspection during authorised post-exploitation.

%prep
%autosetup -n WeBaCoo-%{version}

%build
# Nothing to build: single Perl script.

%install
install -Dpm 0755 webacoo.pl %{buildroot}%{_bindir}/webacoo

%files
%license LICENSE
%doc README CHANGELOG MSF_README TODO
%{_bindir}/webacoo

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.2.3-1
- Initial package of WeBaCoo v0.2.3
