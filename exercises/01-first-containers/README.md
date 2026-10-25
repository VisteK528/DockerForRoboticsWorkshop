# Exercise 01: First containers <!-- omit in toc -->

In this exercise you will learn the basics of Docker containers and how to interact with them using the CLI.
The most useful commands are: `run`, `ps`, `exec`, `logs`, `stop`, `rm` and `images`.

---

## Table of contents <!-- omit in toc -->
- [Hello world](#hello-world)
- [Interactive container](#interactive-container)
- [Where did it go?](#where-did-it-go)
- [Background containers](#background-containers)
- [What have you learned](#what-have-you-learned)
- [Troubleshooting](#troubleshooting)

## Hello world

Run your first container:

```bash
docker run hello-world
```

What happened:
1. Docker looked for the `hello-world` image locally and didn't find it (unless you already ran it to verify your Docker installation).
2. It pulled the image from Docker Hub.
3. It created a container from the image and ran it. The program printed a message and exited.

List the images you have locally:

```bash
docker images
```

## Interactive container

```bash
docker run -it --name playground ubuntu:22.04 bash
```

Let's break the command down:
- `-it` – two flags combined: `-i` (interactive) keeps STDIN open so you can type into the container, and `-t` allocates a pseudo-terminal (TTY), so you get a proper interactive shell.
- `--name playground` – gives the container a name. Without it, Docker picks a random one, e.g. `charming_thompson` or `vibrant_bartik`.
- `ubuntu:22.04` – the image, in **name:tag** form. We didn't specify a registry, so Docker pulled it from Docker Hub.
- `bash` – the command the container runs as its main process.

You're now inside Ubuntu 22.04, even if your host runs a different distro.
Check it yourself:

```bash
cat /etc/os-release
```

Take a look at your shell prompt. It should look similar to this:

```bash
root@1b5bee13157c:/#
```

The first part tells you that you're logged in as the `root` user. The second part, where you would normally see your hostname, is the Docker **CONTAINER ID**.

You can also check which processes are running and inspect the filesystem:

```bash
ps aux
ls /home
```

There are very few processes running inside the container, and the `/home` directory is empty.

**Now let's break something!**

Run:

```bash
apt
```

The `apt` package manager works and prints its help message. (Installing packages would first require `apt update`, because the image ships with empty package lists. We'll get to that in later exercises.)

Now remove the `apt` binary and try again:

```bash
rm /usr/bin/apt
```

```bash
apt
```

This time the shell can't find the executable. Exit the container:

```bash
exit
```

Then run `apt` on your host:

```bash
apt
```

It works perfectly fine. That's another benefit of containerized development: if you break something inside a container, your host machine doesn't suffer.

## Where did it go?

```bash
docker ps          # running containers - playground is not there
docker ps -a       # ALL containers - playground is there, status "Exited"
```

The container stopped because its main process (`bash`) exited. It still exists on disk, with `apt` still deleted. You can start it again:

```bash
docker start -ai playground
apt                # still missing
exit
```

Now start a new container from the same image:

```bash
docker run -it --rm ubuntu:22.04 bash
ls /usr/bin/apt                    # apt is back
exit
```

> [!TIP]
> An **image** is a read-only template. A **container**, created with `docker run`, is an instance of that image.
> If you're familiar with OOP (object-oriented programming), think of images as `classes` and containers as `objects`. That's a good intuition.
> Changes inside a container **never** modify the image, so you can break things freely!
> If you want a container to be removed as soon as you're done with it (i.e. when you exit it), add the `--rm` flag.

## Background containers

Sometimes you need (or want) to run a container in the background, e.g. to host a local LLM service with Ollama and Open WebUI. To do that, add the `-d` (detached) flag to your `docker run` command. For example:

```bash
docker run -d --name ticker ubuntu:22.04 \
  bash -c 'i=0; while true; do echo "tick $i"; i=$((i+1)); sleep 1; done'
```

The container is now running in the background. Check it:

```bash
docker ps
```

The `STATUS` column shows `Up ...`.

To see the container's output, run:

```bash
docker logs ticker
```

This shows the output produced so far. To follow it live, add the `-f` flag (press `Ctrl+C` to stop following):

```bash
docker logs -f ticker
```

Open a second shell inside the running container and list its processes:

```bash
docker exec -it ticker bash
ps aux
```

You can see the loop running. Leave the container with `exit`, and then clean up:

```bash
docker stop ticker             # sends SIGTERM, then SIGKILL after 10 s
docker rm ticker playground    # delete the containers
docker ps -a                   # clean!
```

## What have you learned

| Command                          | What it does                                     |
| -------------------------------- | ------------------------------------------------ |
| `docker run IMAGE [CMD]`         | create and start a new container                 |
| `-it` / `-d` / `--rm` / `--name` | interactive / background / auto-delete / name it |
| `docker ps` / `docker ps -a`     | list running / all containers                    |
| `docker start -ai NAME`          | restart a stopped container and attach to it     |
| `docker exec -it NAME bash`      | open another shell in a running container        |
| `docker logs [-f] NAME`          | show (or follow) a container's output            |
| `docker stop` / `docker rm [-f]` | stop / delete a container                        |
| `docker images` / `docker rmi`   | list / delete images                             |

## Troubleshooting

- **`permission denied while trying to connect to the Docker daemon socket`**: you're not in the `docker` group, or you haven't logged out and back in since adding yourself to it. Run `newgrp docker` to reload your group membership in the current shell.
- **`Conflict. The container name "/playground" is already in use`**: a container with that name already exists (possibly stopped). Remove it with `docker rm -f playground`.
