import sys

from nezumi.cli import main as cli


def main():
    return cli(sys.argv[1:])


if __name__ == '__main__':
    sys.exit(main())
