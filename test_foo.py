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


def parse_dnf_output(output: str):
    """
    Parse the output of 'dnf list --installed' and return a list of DnfPackage instances.
    """
    packages = []
    started = False
    for line in output.splitlines():
        # Skip until we find the header
        if not started:
            if line.strip().startswith("Installed packages"):
                started = True
            continue
        line = line.strip()
        if not line:
            continue
        # Match lines like: bash.x86_64    5.2.37-1.fc42    f141c086c26b4e26b8547764635695a4
        # The columns are separated by one or more spaces, but the package name can contain dots.
        # We'll use regex to split into three columns.
        match = re.match(r"(\S+)\s+(\S+)\s+(\S+)", line)
        if match:
            name, version, repo = match.groups()
            packages.append((name, version))
    return packages



def test_foo():
    if distro.id() == 'debian' or distro.id() == 'ubuntu':
        pkgs = subprocess.run(['dpkg-query', '--list', '--no-pager'], capture_output=True).stdout.decode("utf-8")
        parsed = parse_dpkg_output(pkgs)

    if distro.id() == 'centos' or distro.id() == 'fedora' or distro.id() == 'almalinux' or distro.id() == 'rocky':
        pkgs = subprocess.run(['dnf', '--assumeyes', 'list', '--installed'], capture_output=True).stdout.decode("utf-8")
        parsed = parse_dnf_output(pkgs)

    if 'opensuse' in distro.id():
        pkgs = subprocess.run(['zypper', 'search', '--installed-only', '--details'], capture_output=True).stdout.decode("utf-8")

    assert len(parsed) == 0
