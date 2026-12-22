import os
import subprocess
import sys


def main():
    args = sys.argv
    os.environ["DJANGO_SETTINGS_MODULE"] = "tests.project.settings"
    if len(args) <= 1:
        return
    cmd = args[1]
    subprocess.run(["django-admin", cmd, "--settings", "tests.project.settings", "--pythonpath", "."])


if __name__ == "__main__":
    main()