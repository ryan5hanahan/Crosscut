Name:           responder
Version:        3.2.2.0
Release:        1%{?dist}
Summary:        LLMNR, NBT-NS and MDNS poisoner for credential capture

License:        GPL-3.0-or-later
URL:            https://github.com/lgandx/Responder
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/Responder-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  python3-devel

Requires:       python3
Requires:       python3-netifaces
Requires:       python3-aioquic

%description
Responder is a LLMNR, NBT-NS and MDNS poisoner with built-in rogue
HTTP/SMB/MSSQL/FTP/LDAP authentication servers supporting NTLMv1/NTLMv2/LMv2.
It is used to capture and relay network credentials during assessments.

%prep
%setup -q -n Responder-%{version}

%build
# Run-from-source app: upstream pyproject uses pdm-backend with an SCM version
# source that cannot resolve from a release tarball (no .git). Install the tree
# and drive it with a wrapper, matching how it is run upstream.

%install
appdir=%{_datadir}/%{name}
mkdir -p %{buildroot}$appdir
cp -a Responder.py settings.py utils.py odict.py packets.py \
      DumpHash.py Report.py Responder.conf \
      certs files poisoners servers tools \
      %{buildroot}$appdir/

# Runtime log directory (the tool writes captures here); ship it empty.
mkdir -p %{buildroot}$appdir/logs

# The tree is driven through the wrapper (`python3 .../Responder.py`); the
# modules are imported, not run directly. Strip their `#!/usr/bin/env python`
# shebangs and normalize to 0644 so brp-mangle-shebangs and rpmlint are happy.
find %{buildroot}$appdir -name '*.py' -print0 \
    | xargs -0 -r sed -i '1{/^#!/d}'
find %{buildroot}$appdir -name '*.py' -print0 | xargs -0 -r chmod 0644
# Drop a stray VCS artifact shipped in the tarball.
rm -f %{buildroot}$appdir/tools/MultiRelay/relay-dumps/.gitignore

install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/responder <<EOF
#!/bin/sh
exec python3 %{_datadir}/%{name}/Responder.py "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/responder

%files
%license LICENSE
%doc README.md CHANGELOG.md
%dir %{_datadir}/%{name}
%{_datadir}/%{name}/*.py
%config(noreplace) %{_datadir}/%{name}/Responder.conf
%{_datadir}/%{name}/certs
%{_datadir}/%{name}/files
%{_datadir}/%{name}/poisoners
%{_datadir}/%{name}/servers
%{_datadir}/%{name}/tools
%dir %{_datadir}/%{name}/logs
%{_bindir}/responder

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 3.2.2.0-1
- Initial crosscut package of Responder 3.2.2.0 (run-from-source + wrapper)
