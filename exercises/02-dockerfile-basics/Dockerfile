# 1. Base image: Debian + Python 3.14, "slim" = without extra tools
FROM python:3.14-slim

# 2. Build-time variable, override with `docker build --build-arg WORKSPACE_NAME=...`
ARG WORKSPACE_NAME=ws

# 3. All following instructions run in /${WORKSPACE_NAME} (default: /ws)
WORKDIR /${WORKSPACE_NAME}

# 4. Run a shell command at build time, here: create the src directory
RUN mkdir src

# 5. Copy custom_app/ from the build context (host) into the image
COPY custom_app/ src/custom_app/

# 6. Install the app's Python dependencies
RUN cd src/custom_app/ && pip3 install --no-cache-dir -r requirements.txt

# 7. Environment variable baked into the image, override with `docker run -e ROBOT_NAME=...`
ENV ROBOT_NAME="docker-bot"

# 8. Switch to the app folder for the rest of the build and at run time
WORKDIR /${WORKSPACE_NAME}/src/custom_app

# 9. Default command run when the container starts
CMD ["python", "app.py"]
