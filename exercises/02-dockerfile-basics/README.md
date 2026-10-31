# Exercise 02: Creating your own Docker image <!-- omit in toc -->

In this exercise you will learn how to build a custom Docker image for your application using a `Dockerfile`.

---

## Table of contents <!-- omit in toc -->
- [Build the image](#build-the-image)
- [Run the image](#run-the-image)
- [Build cache](#build-cache)
- [The `.dockerignore` file](#the-dockerignore-file)
- [Your turn: write a Dockerfile from scratch](#your-turn-write-a-dockerfile-from-scratch)
- [What you learned](#what-you-learned)
- [Troubleshooting](#troubleshooting)

## Build the image

This folder contains a `Dockerfile`, a **blueprint** for our image, and a small Python app in `custom_app/`.

> [!NOTE]
> Before building, open the `Dockerfile` and read through it. Each step is commented.

```bash
docker build -t hello-app .
```

- `-t hello-app` – **tag** (name) the image. Without `:something` the tag defaults to `:latest`.
- `.` – the **build context**: the directory whose files `COPY` can see.

> [!TIP]
> The `WORKSPACE_NAME` argument in the Dockerfile can be changed at build time with `--build-arg`:
> `docker build --build-arg WORKSPACE_NAME=different_ws -t hello-app:different_ws .`

Check that the image exists:

```bash
docker images hello-app
```

## Run the image

```bash
docker run --rm hello-app
docker run --rm -e ROBOT_NAME=Rover01 hello-app    # override ENV
docker run --rm -it hello-app bash                 # override CMD (type `exit` to leave)
```

Compare the outputs. What changed and why?

## Build cache

Build again without changing anything:

```bash
docker build -t hello-app .
```

It finishes almost instantly. Every instruction (`RUN`, `COPY`, ...) creates a **layer**, and Docker reuses cached layers as long as the instruction and the files it uses haven't changed.

Now **edit `custom_app/app.py`** (e.g. change the greeting) and build again:

```bash
docker build -t hello-app .
```

This time `COPY custom_app/ src/custom_app/` and **every step after it** are rebuilt.

> [!TIP]
> Put things that change rarely (installing packages) near the top of the Dockerfile and things that change often (your source code) near the bottom.

## The `.dockerignore` file

`.dockerignore` works like `.gitignore`: the files it lists are not sent to the build, so they can't end up in your image. Think of large datasets, rosbags, or secrets.

Create a 200 MB dummy database and build:

```bash
dd if=/dev/urandom of=custom_app/data.db3 bs=1M count=200
docker build -t hello-app:db .
docker images hello-app
```

`hello-app:db` is the same size as `hello-app:latest`, because `.dockerignore` excludes `**/*.db3`.
Now comment out the `**/*.db3` line in `.dockerignore`, then build and compare again:

```bash
docker build -t hello-app:db-big .
docker images hello-app
```

When you're done, delete the file and restore the `**/*.db3` line:

```bash
rm custom_app/data.db3
```

## Your turn: write a Dockerfile from scratch

Create a new folder and write a Dockerfile for an image that:

1. Starts `FROM ubuntu:24.04`
2. Installs the `cowsay` package with `apt`
3. When run with `docker run --rm moo "Hello"`, prints a cow saying "Hello"
4. When run without arguments, the cow says a default message

> [!TIP]
> 1. Use `apt-get update && apt-get install -y <package>` in **one** `RUN` step.
> 2. The `cowsay` binary is at `/usr/games/cowsay`.
> 3. You may need both `ENTRYPOINT` and `CMD`.

Test it:

```bash
docker build -t moo <your-folder>/
docker run --rm moo
docker run --rm moo "Docker is fun"
```

> [!NOTE]
> Stuck? Just ask us, we're here to help!

## What you learned

| Instruction        | Does                                                         |
| ------------------ | ------------------------------------------------------------ |
| `FROM`             | base image to start from                                     |
| `ARG`              | variable available **only at build time** (`--build-arg`)    |
| `WORKDIR`          | set (and create) the working directory                       |
| `COPY src dst`     | copy files from the build context into the image             |
| `RUN cmd`          | run a command **at build time**, creating a new layer        |
| `ENV K=V`          | environment variable (build + run time, `docker run -e`)     |
| `CMD [...]`        | default command **at run time** (easy to override)           |
| `ENTRYPOINT [...]` | the fixed executable; `CMD` becomes its default arguments    |

## Troubleshooting

- **`COPY failed: file not found`**: you ran `docker build` from a different folder. The last argument (`.`) is the build context, and `COPY` paths are relative to it.
- **pip/apt errors during the build**: check your internet connection. Downloads happen at build time.
- **`permission denied while trying to connect to the Docker daemon socket`**: see [Exercise 01 troubleshooting](../01-first-containers/README.md#troubleshooting).
