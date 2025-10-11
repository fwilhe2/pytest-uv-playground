import subprocess
import distro
import re

def parse_dpkg_output(cli_output):
    programs = []
    lines = cli_output.split('\n')
    header_found = False

    for line in lines:
        if re.match(r'^\+\+\+', line):  # Find header divider line
            header_found = True
            continue
        if not header_found or not line.strip():
            continue

        # Each line format: ii  name  version  architecture  description
        parts = line.split(None, 4)
        if len(parts) >= 3:
            status, name, version = parts[:3]
            if status == 'ii':  # Only installed
                programs.append((name, version))
    return programs






def test_foo():
    if distro.id() == 'debian' or distro.id() == 'ubuntu':
        pkgs = subprocess.run(['dpkg-query', '--list', '--no-pager'], capture_output=True).stdout.decode("utf-8")
        parsed = parse_dpkg_output(pkgs)

    if distro.id() == 'centos' or distro.id() == 'fedora' or distro.id() == 'almalinux' or distro.id() == 'rocky':
        pkgs = subprocess.run(['dnf', '--assumeyes', 'list', 'installed'], capture_output=True).stdout.decode("utf-8")

    if 'opensuse' in distro.id():
        pkgs = subprocess.run(['zypper', 'search', '--installed-only', '--details'], capture_output=True).stdout.decode("utf-8")

    assert len(parsed) == 0
