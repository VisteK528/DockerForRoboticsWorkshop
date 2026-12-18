# Exercise 03: Volumes, ports & networks <!-- omit in toc -->

During this exercise you will learn how to move data **into** and **out of** containers, and let containers talk to each other.

## Table of contents <!-- omit in toc -->
- [Bind mount: give a container your config file](#bind-mount-give-a-container-your-config-file)
- [Bind mounts \& file ownership](#bind-mounts--file-ownership)
- [Named volume: data that survives the container](#named-volume-data-that-survives-the-container)
- [Publishing a port](#publishing-a-port)
- [Networks: containers talking to each other](#networks-containers-talking-to-each-other)
- [What you learned](#what-you-learned)
- [Troubleshooting](#troubleshooting)

## Bind mount: give a container your config file

We'll reuse the image from exercise 02. It prints `config/robot.yaml` if it exists:

```bash
docker run --rm hello-app                                            # "No config file mounted."
docker run --rm -v "$PWD/config:/ws/src/custom_app/config:ro" hello-app   # reads your file!
```

- `/ws/src/custom_app/config`: the app reads `config/robot.yaml` relative to its working directory (the last `WORKDIR` in the exercise 02 `Dockerfile`).
- `$PWD/config` must be an **absolute** path (that's why we use `$PWD`).
- `:ro` = read-only: the container can't modify your files.

Edit `config/robot.yaml` and run again. The change shows up **without rebuilding** the image.

## Bind mounts & file ownership

```bash
docker run --rm -v "$PWD:/work" ubuntu:24.04 touch /work/made_by_container.txt
echo "my notes" >> made_by_container.txt
```

```bash
ls -l made_by_container.txt                  # owner: root!
rm -f made_by_container.txt                  # deleting works (you own the folder)
```

Imagine the same thing with a whole `build/` folder that you can't modify anymore.
The container runs as **root** by default, so files it creates on your disk belong to root. 

> [!TIP]
> Run the container as **your** user

```bash
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/work" ubuntu:24.04 touch /work/made_by_me.txt
ls -l made_by_me.txt              # owner: you
rm made_by_me.txt
```

## Named volume: data that survives the container

```bash
docker volume create robot-logs

# Run this line 3 times:
docker run --rm -v robot-logs:/logs ubuntu:24.04 bash -c 'date >> /logs/boot.log; cat /logs/boot.log'
```

Every run is a **new** container (`--rm`), but the log keeps growing because it lives in the volume.

```bash
docker volume ls
docker volume inspect robot-logs     # "Mountpoint" = where Docker keeps it on disk
docker volume rm robot-logs
```

## Publishing a port

Start a web server in a container, serving the `site/` folder (bind mount!):

```bash
docker run -d --rm --name dashboard -p 8080:8000 -v "$PWD/site:/site:ro" -w /site python:3.14-slim python -m http.server 8000
```

- Inside the container the server listens on port **8000**.
- `-p 8080:8000` forwards your laptop's port **8080** → container port **8000**.

Open http://localhost:8080 in your browser. Edit `site/index.html` and refresh.

> [!TIP]
> Change values in the section marked by `CHANGE FROM HERE` and `CHANGE TO HERE` comments in the `index.html` file.

Try running a second one on the same host port: `-p 8080:8000` again. What happens? Why?

## Networks: containers talking to each other

Create a **user-defined network** and put the server on it:

```bash
docker network create lab
docker network connect lab dashboard
```

Now start another container on the same network and reach the server **by its container name**:

```bash
docker run --rm --network lab python:3.14-slim python -c "import urllib.request; print(urllib.request.urlopen('http://dashboard:8000').read().decode()[:120])"
```

Docker runs a small DNS server for user-defined networks, so container names work as hostnames.
(The container port 8000 is used here: `-p` is only for traffic coming from *outside* Docker.)

Clean up:

```bash
docker rm -f dashboard
docker network rm lab
```

## What you learned

| Command                            | Does                                                                  |
| ---------------------------------- | --------------------------------------------------------------------- |
| `-v /abs/host/path:/path[:ro]`     | bind mount a host directory/file                                      |
| `-v name:/path`                    | mount a named volume (`docker volume ls/rm`)                          |
| `--user "$(id -u):$(id -g)"`       | run as your user → files on bind mounts belong to you                 |
| `-p 8080:8000`                     | publish container port 8000 on host port 8080                         |
| `-w /dir`                          | working directory for the command                                     |
| `docker network create/connect/rm` | manage networks; containers on one network resolve each other by name |

## Troubleshooting

- **`Bind for 0.0.0.0:8080 failed: port is already allocated`**: something (another container?) already
  uses host port 8080. Pick another one: `-p 8081:8000`.
- **The mounted folder is empty inside the container**: the host path was relative or misspelled.
  Docker then silently creates an empty directory. Always use `"$PWD/..."`.
