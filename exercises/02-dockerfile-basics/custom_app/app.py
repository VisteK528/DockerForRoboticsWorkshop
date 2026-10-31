import os
import platform
import requests  # third-party dependency, installed from requirements.txt

ROBOT_NAME = os.environ.get("ROBOT_NAME", "unnamed-robot")


def main():
    print(f"Hello from {ROBOT_NAME}!")
    print(f"Python {platform.python_version()} on {platform.system()} {platform.machine()}")
    print(f"requests library version: {requests.__version__}")

    config_path = "/app/config/robot.txt"
    if os.path.exists(config_path):
        with open(config_path) as f:
            print(f"Config file says: {f.read().strip()}")
    else:
        print("No config file mounted.")


if __name__ == "__main__":
    main()
