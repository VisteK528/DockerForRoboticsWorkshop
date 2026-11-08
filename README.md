# Docker For Robotics - workshop

In modern robotics, which is highly interconnected with computer science, the idea of containerization is getting more and more popular. The pros of dockerized software greatly outweigh the cons. This workshop is merely an introduction, but very useful I think, for people who don't have much experience with this approach. I hope you will enjoy these few hours and leave richer in knowledge and inspired to go deeper into Docker world!


## Before the workshop - prerequisites
### Laptop and OS
This workshop relies heavily on self-practice from every participant, so you have to bring your own laptop to get the most of it.
The exercises are designed to be run on a Linux system (Ubuntu 24.04 / Ubuntu 26.04 is recommended). 
### Docker installation
During the workshop there will not be much time to setup the Docker for each participant, so I highly recommend installing the Docker engine on your own before the workshop. For the installation process, please follow the official docker [guide](https://docs.docker.com/engine/install/ubuntu/).

> [!TIP]
> I recommend using the single script installation
>```bash
> curl -fsSL https://get.docker.com -o get-docker.sh
> sudo sh ./get-docker.sh
> ```

To verify the installation process, run the command:
```bash
docker run hello-world
```

If the installation process was successful, you should be seeing a greeting message.

### VSCode and extensions

During the workshop some interactions with `Dockerfile`, `docker-compose.yml` and other will be done, so for that purpose
as well as for reading the `README.md` files for each exercise I recommend installing `VSCode` editor on your machine.

If you're using the Ubuntu / Debian OS I recommend using `snap`:
```bash
sudo snap install --classic code
```

For other distros, please follow the official [guide](https://code.visualstudio.com/docs/setup/linux).


After the successful installation, please install these extensions to VSCode. They'll be quite useful.
```bash
code --install-extension ms-python.python
code --install-extension redhat.vscode-yaml
code --install-extension docker.docker
code --install-extension ms-azuretools.vscode-docker
code --install-extension ms-vscode-remote.remote-containers  
```

## Agenda

The workshop consists of 4 exercises covering the basics of Docker development:
1. First containers - Docker basics
2. Introduction to Dockerfiles
3. Communication with containers - mounts, volumes and networks
4. Docker compose files


## References
- Docker docs: <https://docs.docker.com/get-started/>
- Dockerfile reference: <https://docs.docker.com/reference/dockerfile/>
- Official ROS images: <https://hub.docker.com/_/ros> and <https://hub.docker.com/r/osrf/ros>
- ROS 2 Jazzy docs: <https://docs.ros.org/en/jazzy/>