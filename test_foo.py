import subprocess
import distro
import re


def sh(script):
    return subprocess.run(['bash', '-c', script], capture_output=True).stdout.decode("utf-8")


def parse_dpkg_output(cli_output):
    programs = {}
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
            status, name_arch, version = parts[:3]
            name = name_arch.split(':')[0] # get rid of architecture
            if status == 'ii':  # Only installed
                programs[name] = version
    return programs


def parse_dnf_output(output: str):
    packages = {}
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
            name_arch, version, repo = match.groups()
            name = name_arch.split('.')[0] # get rid of architecture
            packages[name] = version
    return packages



def test_foo():
    if distro.id() == 'debian' or distro.id() == 'ubuntu':
        pkgs = sh('dpkg-query --list --no-pager')
        installed_packages = parse_dpkg_output(pkgs)

    if distro.id() == 'centos' or distro.id() == 'fedora' or distro.id() == 'almalinux' or distro.id() == 'rocky':
        pkgs = sh('dnf --assumeyes list --installed')
        installed_packages = parse_dnf_output(pkgs)

    if 'opensuse' in distro.id():
        pkgs = sh('zypper search --installed-only --details')

    expected_packages = ['bash', 'vim', 'mksh']

    assert all(package in installed_packages for package in expected_packages), f"Not all of {expected_packages} in {installed_packages.keys()}"
