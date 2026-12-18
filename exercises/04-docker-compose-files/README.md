# Exercise 04: Docker Compose <!-- omit in toc -->

In exercises 01–03 every container needed a long `docker run ...` command full of flags. A real robot runs many programs at once (drivers, controllers, a web UI, loggers), and typing all of those by hand doesn't scale.
In this exercise you will learn how to describe a whole **multi-container stack** in a single `compose.yaml` file and manage it with `docker compose`.

---

## Table of contents <!-- omit in toc -->
- [From `docker run` to `compose.yaml`](#from-docker-run-to-composeyaml)
- [Start the whole stack](#start-the-whole-stack)
- [Networking for free](#networking-for-free)
- [Startup order \& health checks](#startup-order--health-checks)
- [Variables and the `.env` file](#variables-and-the-env-file)
- [Lifecycle: restart, stop, down](#lifecycle-restart-stop-down)
- [Your turn: compose the earlier exercises](#your-turn-compose-the-earlier-exercises)
- [What you learned](#what-you-learned)
- [Troubleshooting](#troubleshooting)

## From `docker run` to `compose.yaml`

Remember the dashboard from exercise 03?

```bash
docker run -d --rm --name dashboard -p 8080:8000 -v "$PWD/site:/site:ro" -w /site python:3.14-slim python -m http.server 8000
```

The same container written as a compose service:

```yaml
services:
  dashboard:
    image: python:3.14-slim
    working_dir: /site
    command: python -m http.server 8000
    ports:
      - "8080:8000"
    volumes:
      - ./site:/site:ro
```

It's longer, but it's readable, you can commit it to git, and nobody has to remember the flags anymore.

| `docker run` flag / command    | `compose.yaml` key                         |
| ------------------------------ | ------------------------------------------ |
| `IMAGE`                        | `image:`                                   |
| `docker build -t name ./dir`   | `build: ./dir`                             |
| `[CMD]` at the end             | `command:`                                 |
| `--name`                       | the service name (`dashboard:`)            |
| `-e KEY=VALUE`                 | `environment:`                             |
| `-p 8080:8000`                 | `ports:`                                   |
| `-v src:dst[:ro]`              | `volumes:`                                 |
| `-w /dir`                      | `working_dir:`                             |
| `--user`                       | `user:`                                    |
| `--network`                    | `networks:` (usually not needed, see below) |
| `-d`                           | `docker compose up -d`                     |

> [!NOTE]
> Use `docker compose` (with a space). It's the Compose plugin that comes with the Docker installation from the prerequisites.
> The old standalone `docker-compose` (with a dash) is deprecated.

## Start the whole stack

This folder contains a small "robot stack" made of three services:

```
robot      (built from ./robot)  ──writes status.json──►  [ volume: telemetry ]
                                                                  │ read-only
dashboard  (python http.server)  ◄────────────────────────────────┘   published on localhost:8080
    ▲
    └── monitor  (python script) asks http://dashboard:8000 every 3 s
```

- `robot` – a fake robot (`robot/robot.py`), which simulates battery, speed and mode, and writes them to a file every second.
- `dashboard` – the web page from exercise 03, but now it shows the robot's **live** data.
- `monitor` – a script (`monitor/monitor.py`) that reads the data over the network and warns about a low battery.

> [!NOTE]
> Before starting, open `compose.yaml` and read through it. Each step is commented, just like the `Dockerfile` in exercise 02.

Start everything with **one** command:

```bash
docker compose up -d --build
```

- `up` – create (and, if needed, build) everything defined in `compose.yaml`: images, containers, the network and volumes.
- `-d` – detached, just like `docker run -d`.
- `--build` – rebuild images of services that have a `build:` key (here: `robot`).

See what's running:

```bash
docker compose ps
```

Open http://localhost:8080. This time you don't edit anything: the numbers change by themselves, because the `robot` container keeps writing new data into the volume that the `dashboard` serves.

Look at the logs of one service, or of all of them at once (each service gets its own color):

```bash
docker compose logs -f robot
docker compose logs -f
```

Press `Ctrl+C` to stop following. The containers keep running.

> [!TIP]
> All `docker compose` commands work on the `compose.yaml` in your **current folder**. Run them from `exercises/04-docker-compose-files/`.

## Networking for free

In exercise 03 you had to run `docker network create` and `docker network connect` yourself. Compose does it for you:

```bash
docker network ls
```

There's a network called `04-docker-compose-files_default`. Compose creates one network per **project** and connects every service to it.
The project name is, by default, the name of the folder that contains `compose.yaml` (you can change it with `docker compose -p <name> ...`).
That's also why the containers are called `04-docker-compose-files-robot-1` and so on.

On this network, **service names work as hostnames**. Look at `monitor/monitor.py`: it reads `http://dashboard:8000/data/status.json`. Check the monitor's logs:

```bash
docker compose logs monitor
```

You can also check the DNS yourself from inside the dashboard:

```bash
docker compose exec dashboard python -c "import socket; print(socket.gethostbyname('robot'))"
```

- `docker compose exec SERVICE CMD` – like `docker exec`, but you use the service name, not the container name.
- The monitor uses port **8000** (the container port), not 8080. `ports:` is only for traffic coming from **outside** Docker, e.g. your browser.

## Startup order & health checks

The monitor makes no sense without the dashboard, so it should start only when the dashboard is **ready**. Look at these two parts of `compose.yaml`:

```yaml
  dashboard:
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000')"]
      interval: 5s
  monitor:
    depends_on:
      dashboard:
        condition: service_healthy
```

- `healthcheck` – a command Docker runs regularly inside the container. Exit code 0 means *healthy*.
- `depends_on` with `condition: service_healthy` – start `monitor` only after `dashboard` is healthy.

Restart the stack and watch the order (no `-d` this time, press `Ctrl+C` to stop everything):

```bash
docker compose down
docker compose up
```

At the top you should see `Container ...-dashboard-1 Waiting`, then `Healthy`. Only after that does the monitor start and print its first line. In another terminal, `docker compose ps` shows `(healthy)` next to the dashboard.

> [!TIP]
> `depends_on` **without** a condition only waits until the other container has **started**, not until the program inside is ready.
> This matters a lot in robotics: a node that starts before its driver is ready will often just crash.

Start it in the background again before moving on:

```bash
docker compose up -d
```

## Variables and the `.env` file

Open `compose.yaml` and find `${ROBOT_NAME}` and `${DASHBOARD_PORT:-8080}`. Their values come from the `.env` file in this folder, which `docker compose` reads automatically.
`${DASHBOARD_PORT:-8080}` means "use `DASHBOARD_PORT`, or `8080` if it's not set".

See the final file with all variables filled in:

```bash
docker compose config
```

Now edit `.env`: change `ROBOT_NAME` to your own robot name and `DASHBOARD_PORT` to `8081`. Then:

```bash
docker compose up -d
```

Compose compares the file with what's running and recreates **only** the services that changed (`robot` and `dashboard`). The monitor keeps running.
Open http://localhost:8081 and check the robot name.

You can also override a variable just for one command:

```bash
ROBOT_NAME=Rover01 docker compose up -d
```

> [!NOTE]
> Restore `DASHBOARD_PORT=8080` in `.env` and run `docker compose up -d` again before continuing.

> [!TIP]
> `.env` is a great place for settings that differ between machines (robot name, ports, IP addresses, your user ID).
> Never put passwords or API keys in a `.env` that you commit to git.

## Lifecycle: restart, stop, down

**Automatic restart.** The `robot` service has `restart: unless-stopped`. Let's "crash" it by sending a signal to its main process (PID 1):

```bash
docker compose exec robot python -c "import os, signal; os.kill(1, signal.SIGTERM)"
docker compose ps robot
docker compose logs robot | grep -E "signal|booting"
```

The robot died, and Docker started it again on its own. The `STATUS` column shows it's been up for only a few seconds.
Without the restart policy it would have stayed `Exited`. On a real robot, `restart:` is what brings your drivers back after a crash or a reboot.

> [!NOTE]
> The slim image doesn't even have the `kill` command, which is why we use Python to send the signal.

**Stopping and starting.**

```bash
docker compose stop robot        # stop one service (the restart policy respects that)
docker compose start robot
docker compose restart robot
```

**Removing everything.**

```bash
docker compose down
docker compose up -d
docker compose logs robot | grep booting
```

`down` removes the containers and the network, but **keeps named volumes**. The robot boots with the battery level it had before, because it reads its last state from the `telemetry` volume (remember the `robot-logs` volume from exercise 03?).

To also delete the volumes, add `-v`:

```bash
docker compose down -v
docker compose up -d
docker compose logs robot | grep booting       # battery at 100% again
```

> [!TIP]
> Notice how quickly the stack stops. Python running as PID 1 ignores `SIGTERM` by default, so Docker would wait 10 s and then kill it.
> `robot.py` handles `SIGTERM` itself, and `dashboard` and `monitor` use `init: true`, which adds a tiny init process that forwards the signal.

When you're done, clean up:

```bash
docker compose down -v
```

## Your turn: compose the earlier exercises

Create a folder `your_turn/` inside this exercise and write a `your_turn/compose.yaml` with these services:

1. **`hello`** – the app from exercise 02:
   - built from `../../02-dockerfile-basics`, with the build argument `WORKSPACE_NAME` set to `compose_ws`,
   - `ROBOT_NAME` set to any name you like,
   - the `config/` folder from exercise 03 mounted **read-only**, so the app prints the config file.
2. **`moo`** – your cowsay image from exercise 02 (built from your folder), saying a different message than the default one.
3. **Bonus: `scratch`** – an `ubuntu:24.04` container that creates a file in a bind-mounted folder `./out`, and the file must belong to **you**, not to root.

Run each service once and check the output:

```bash
cd your_turn
docker compose run --rm --build hello
docker compose run --rm --build moo
mkdir -p out          # create it yourself, otherwise Docker creates it owned by root
docker compose run --rm scratch && ls -l out/
```

`docker compose run --rm SERVICE` starts a one-off container of a service and removes it afterwards. It's handy for services that do one thing and exit.

> [!TIP]
> 1. Relative paths in `compose.yaml` (`build:`, `volumes:`) are relative to the **compose file**, not to your shell's current folder.
> 2. `build:` can be a path, or a mapping with `context:` and `args:`.
> 3. The app reads `config/robot.yaml` relative to its working directory. With `WORKSPACE_NAME=compose_ws`, where is that? Look at the `WORKDIR` lines in the exercise 02 `Dockerfile`.
> 4. `command:` replaces `CMD`, so with an `ENTRYPOINT` it becomes its arguments.
> 5. For the bonus: `user: "${UID}:${GID}"`. Your shell doesn't export these variables, so put them in `your_turn/.env`:
>    `echo "UID=$(id -u)" > .env && echo "GID=$(id -g)" >> .env`

> [!NOTE]
> Stuck? Just ask us, we're here to help!

## What you learned

| Command                                | Does                                                              |
| -------------------------------------- | ----------------------------------------------------------------- |
| `docker compose up [-d] [--build]`     | create/start the whole stack (in the background, rebuilding images) |
| `docker compose ps`                    | list the project's containers, with health status                 |
| `docker compose logs [-f] [SERVICE]`   | show (or follow) logs of all or one service                       |
| `docker compose exec SERVICE CMD`      | run a command in a running service                                |
| `docker compose run --rm SERVICE`      | run a one-off container of a service                              |
| `docker compose config`                | show the final file with variables filled in                      |
| `docker compose stop/start/restart`    | control running services                                          |
| `docker compose down [-v]`             | remove containers and network (and volumes)                       |

| `compose.yaml` key           | Does                                                              |
| ---------------------------- | ----------------------------------------------------------------- |
| `image:` / `build:`          | use an existing image / build one from a Dockerfile (`args:`)     |
| `command:`                   | override `CMD`                                                    |
| `environment:`               | environment variables (`-e`)                                      |
| `ports:` / `volumes:`        | `-p` / `-v`, relative paths allowed                               |
| `working_dir:` / `user:`     | `-w` / `--user`                                                   |
| `depends_on:` + `healthcheck:` | start order, waiting until a service is actually ready          |
| `restart:`                   | restart a service automatically when it dies                      |
| `init:`                      | add an init process that forwards signals                         |
| `${VAR:-default}` + `.env`   | variable substitution                                             |

## Troubleshooting

- **`docker: 'compose' is not a docker command`**: the Compose plugin is missing. Install it with `sudo apt install docker-compose-plugin`.
- **`Bind for 0.0.0.0:8080 failed: port is already allocated`**: maybe the `dashboard` container from exercise 03 is still running (`docker rm -f dashboard`), or something else uses the port. Change `DASHBOARD_PORT` in `.env`.
- **`no configuration file provided: not found`**: you're not in the folder with `compose.yaml`. `cd` into it, or use `docker compose -f path/to/compose.yaml ...`.
- **I changed `robot/robot.py`, but nothing changed**: the code is baked into the image. Run `docker compose up -d --build`.
- **The dashboard says "Waiting for data..."**: the robot isn't writing anything. Check `docker compose ps` and `docker compose logs robot`.
- **The battery is back at 100%**: you ran `docker compose down -v`, which deleted the `telemetry` volume. That's expected.
