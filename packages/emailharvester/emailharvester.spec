# Run-from-source Python app: a main script plus a plugins/ directory it loads
# at import time. Upstream looks for "plugins/" relative to the current working
# directory; we patch it to resolve the directory next to the script, then
# install the tree into a private libexec dir with a wrapper on $PATH.
%global __brp_python_bytecompile %{nil}

Name:           emailharvester
Version:        1.3.2
Release:        1%{?dist}
Summary:        Harvest e-mail addresses for a domain from search engines

License:        GPL-3.0-or-later
URL:            https://github.com/maldevel/EmailHarvester
Source0:        %{url}/archive/refs/tags/%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       python3
Requires:       python3-requests
Requires:       python3-termcolor
Requires:       python3-colorama
Requires:       python3-validators
# Needed so the %%check can import the tool and print help.
BuildRequires:  python3-requests
BuildRequires:  python3-termcolor
BuildRequires:  python3-colorama
BuildRequires:  python3-validators

%description
EmailHarvester gathers e-mail addresses associated with a target domain by
querying a range of public search engines and services through a pluggable set
of back-ends (Google, Bing, Yahoo, Baidu, GitHub, LinkedIn and more). It is
used for open-source intelligence gathering during the reconnaissance phase of
an assessment.

%prep
%autosetup -n EmailHarvester-%{version}
# Upstream hard-codes a CWD-relative "plugins/" path; resolve it next to the
# installed script so the tool works regardless of the working directory.
sed -i 's#^\(\s*\)path = "plugins/"#\1path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plugins")#' EmailHarvester.py

%build
# Nothing to compile.

%install
install -d %{buildroot}%{_libexecdir}/%{name}
sed "1s|^#!.*|#!%{__python3}|" EmailHarvester.py > %{buildroot}%{_libexecdir}/%{name}/EmailHarvester.py
chmod 0755 %{buildroot}%{_libexecdir}/%{name}/EmailHarvester.py
cp -a plugins %{buildroot}%{_libexecdir}/%{name}/plugins
find %{buildroot}%{_libexecdir}/%{name}/plugins -type f -name '*.py' -exec chmod 0644 {} +
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{name} <<EOF
#!/bin/sh
exec %{__python3} %{_libexecdir}/%{name}/EmailHarvester.py "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{name}

%check
%{buildroot}%{_bindir}/%{name} -h 2>&1 | grep -qi 'EmailHarvester\|usage'

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}
%{_libexecdir}/%{name}/

%changelog
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 1.3.2-1
- Initial crosscut package of EmailHarvester 1.3.2 (plugin path patched to script dir)
