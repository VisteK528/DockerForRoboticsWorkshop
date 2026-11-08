# Same pattern as exercise 02, but no pip install: the robot uses only the standard library
FROM python:3.14-slim

WORKDIR /app

COPY robot.py .

# Default name, overridden by `environment:` in compose.yaml
ENV ROBOT_NAME="docker-bot"

# -u = unbuffered output, so `docker compose logs` shows lines immediately
CMD ["python", "-u", "robot.py"]
