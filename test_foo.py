import subprocess
import distro

def test_foo():
    if distro.id() == 'debian' or distro.id() == 'ubuntu':
        pkgs = subprocess.run(['dpkg-query', '--list', '--no-pager'], capture_output=True)

    if distro.id() == 'centos' or distro.id() == 'fedora' or distro.id() == 'almalinux' or distro.id() == 'rocky':
        pkgs = subprocess.run(['dnf', '--assumeyes', 'list', 'installed'], capture_output=True)

    if 'opensuse' in distro.id():
        pkgs = subprocess.run(['zypper', 'search', '--installed-only', '--details'], capture_output=True)

    assert 'mksh' in str(pkgs.stdout)
