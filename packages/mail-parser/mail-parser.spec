Name:           mail-parser
Version:        4.17.0
Release:        1%{?dist}
Summary:        Parse e-mail messages into a structured, easy-to-inspect form

License:        Apache-2.0
URL:            https://github.com/SpamScope/mail-parser
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3-devel

%description
mail-parser takes raw RFC 2822 e-mail messages (including Outlook .msg once
converted) and parses them into structured data: headers, addresses, subject,
body, attachments and metadata. It exposes both a library and a command-line
tool, and is widely used for phishing and malware e-mail triage.

%prep
%autosetup -n %{name}-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files mailparser

%check
%pyproject_check_import

%files -f %{pyproject_files}
%license LICENSE.txt
%doc README.md
%{_bindir}/mail-parser

%changelog
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 4.17.0-1
- Initial crosscut package of mail-parser 4.17.0
