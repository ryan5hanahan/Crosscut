# theHarvester is a run-from-source OSINT tool. Its 4.x line is an asyncio
# application whose package (theHarvester/) is executed as `python3 -m
# theHarvester`; there is no clean console entry point we can install with the
# Python macros without pulling in its exact-pinned dependency set. We ship the
# tree under %{_datadir} and exec the module via a wrapper that sets PYTHONPATH.
#
# NOTE: Several upstream runtime dependencies are NOT packaged for Fedora
# (aiomultiprocess, ujson, aiodns, aiofiles, aiohttp-socks, aiosqlite, censys,
# shodan, playwright, fastapi, slowapi, uvicorn, retrying). The modules that use
# them require those to be installed separately (e.g. via pip into a venv).
%global __brp_python_bytecompile %{nil}
%global __brp_mangle_shebangs %{nil}

Name:           theharvester
Version:        4.11.1
Release:        1%{?dist}
Summary:        Gather e-mail accounts and subdomain names from public sources

License:        GPL-2.0-only
URL:            https://github.com/laramies/theHarvester
Source0:        https://github.com/laramies/theHarvester/archive/refs/tags/%{version}.tar.gz#/theHarvester-%{version}.tar.gz

BuildArch:      noarch
Requires:       python3
# Subset of runtime dependencies available in Fedora (see NOTE above).
Requires:       python3dist(anyio)
Requires:       python3dist(aiohttp)
Requires:       python3dist(beautifulsoup4)
Requires:       python3dist(dnspython)
Requires:       python3dist(lxml)
Requires:       python3dist(netaddr)
Requires:       python3dist(pyyaml)
Requires:       python3dist(httpx)
Requires:       python3dist(python-dateutil)
Requires:       python3dist(certifi)

%description
theHarvester is a tool for gathering open source intelligence (OSINT) on a
company or domain: e-mail addresses, subdomains, hosts, employee names, open
ports and banners from public sources. It runs from source via the
theHarvester launcher.

%prep
%autosetup -n theHarvester-%{version}

# Ship the upstream checkout as data entered only through the %{_bindir}
# wrapper(s): drop VCS metadata and strip the now-pointless python shebangs and
# exec bits so rpmlint does not flag every vendored module.
rm -rf .git .github .gitignore .gitattributes .dockerignore .pylintrc .git-blame-ignore-revs
find . -name .gitkeep -delete
for f in $(grep -rlI '^#!' . 2>/dev/null); do
    sed -i '1{/^#!/d}' "$f"
done
find . -type f -exec chmod a-x {} +

%build
# Nothing to build: run-from-source Python application.

%install
install -d %{buildroot}%{_datadir}/%{name}
cp -a . %{buildroot}%{_datadir}/%{name}/
# Drop the copies shipped separately via %%license/%%doc to avoid duplicates.
(cd %{buildroot}%{_datadir}/%{name} && rm -f README.md README/COPYING)
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/theHarvester <<EOF
#!/bin/sh
exec env PYTHONPATH="%{_datadir}/%{name}\${PYTHONPATH:+:\$PYTHONPATH}" %{__python3} -m theHarvester "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/theHarvester

%files
%license README/COPYING
%doc README.md
%{_datadir}/%{name}/
%{_bindir}/theHarvester

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 4.11.1-1
- Initial package (run-from-source, datadir + wrapper)
