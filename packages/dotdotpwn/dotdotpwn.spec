# DotDotPwn is a run-from-source Perl application: a driver script
# (dotdotpwn.pl) plus a DotDotPwn/ module tree it loads via `use lib`. There
# is no install target, so we ship the tree under %{_datadir} and exec it
# through a thin wrapper that points PERL5LIB at that tree.
%global __brp_mangle_shebangs %{nil}

Name:           dotdotpwn
Version:        3.0.2
Release:        1%{?dist}
Summary:        Directory traversal fuzzer

License:        GPL-3.0-or-later
URL:            https://github.com/wireghoul/dotdotpwn
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       perl-interpreter
Requires:       perl(HTTP::Request)
Requires:       perl(LWP::UserAgent)
Requires:       perl(IO::Socket::SSL)
Requires:       perl(Net::FTP)
Requires:       perl(Time::HiRes)

%description
DotDotPwn is a flexible, intelligent directory traversal fuzzer. It detects
path traversal vulnerabilities in HTTP, HTTP URL, FTP and TFTP services and in
generic payload-driven protocols, using a traversal engine that generates
combinations of dot-dot-slash patterns with configurable depth and encodings.

%prep
%autosetup -n %{name}-%{version}
rm -rf .git .gitignore
# Ship module and script sources as data entered only through the wrapper:
# drop the Perl shebangs rpmlint would flag on non-executable files.
for f in $(grep -rlI '^#!' . 2>/dev/null); do
    sed -i '1{/^#!/d}' "$f"
done
find . -type f -exec chmod a-x {} +

%build
# Nothing to build: run-from-source Perl application.

%install
install -d %{buildroot}%{_datadir}/%{name}
cp -a DotDotPwn dotdotpwn.pl %{buildroot}%{_datadir}/%{name}/
# Payload samples and the reports directory the tool references at runtime.
install -p -m 0644 payload_sample_1.txt payload_sample_2.txt %{buildroot}%{_datadir}/%{name}/
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{name} <<EOF
#!/bin/sh
export PERL5LIB="%{_datadir}/%{name}\${PERL5LIB:+:\$PERL5LIB}"
exec %{__perl} %{_datadir}/%{name}/dotdotpwn.pl "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{name}

%files
%license LICENSE.txt
%doc README.txt EXAMPLES.txt CHANGELOG.txt AUTHORS.txt
%{_datadir}/%{name}/
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 3.0.2-1
- Initial package (run-from-source Perl, datadir + wrapper)
