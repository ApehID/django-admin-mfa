import os
import sys

from django.core.management import execute_from_command_line


def main():
    argv = sys.argv[:]
    os.environ["DJANGO_SETTINGS_MODULE"] = "tests.project.settings"
    execute_from_command_line(argv)


if __name__ == "__main__":
    main()
