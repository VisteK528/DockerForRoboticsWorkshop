import os
import platform

import yaml  # third-party dependency, installed from requirements.txt

ROBOT_NAME = os.environ.get("ROBOT_NAME", "unnamed-robot")


def main():
    print(f"Hello from {ROBOT_NAME}!")
    print(f"Python {platform.python_version()} on {platform.system()} {platform.machine()}")
    print(f"yaml library version: {yaml.__version__}")

    config_path = "config/robot.yaml"
    if os.path.exists(config_path):
        with open(config_path) as f:
            print("Config file:")
            print(f"{yaml.safe_load(f)}")
    else:
        print("No config file mounted.")


if __name__ == "__main__":
    main()
