Name:           instaloader
Version:        4.16.1
Release:        1%{?dist}
Summary:        Download pictures and metadata from Instagram for OSINT

License:        MIT
URL:            https://github.com/instaloader/instaloader
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3-devel

%description
Instaloader downloads public and private pictures, videos, captions and other
metadata from Instagram, including posts, stories, highlights and profile
information. It is commonly used for open-source intelligence gathering and
archival of public social-media content.

%prep
%autosetup -n %{name}-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files instaloader

%check
%pyproject_check_import

%files -f %{pyproject_files}
%license LICENSE
%doc README.rst
%{_bindir}/instaloader

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 4.16.1-1
- Initial crosscut package of instaloader 4.16.1
