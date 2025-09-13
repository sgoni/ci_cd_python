# make build
# make dev
# make stage
# make prod

IMAGE_NAME=ci-cd-tool:latest
DOCKER_RUN=docker run --rm -it -v /var/run/docker.sock:/var/run/docker.sock -v $(PWD):/app

build:
	docker build -t $(IMAGE_NAME) .

dev:
	$(DOCKER_RUN) -e CONFIG_FILE=.env.dev $(IMAGE_NAME)

stage:
	$(DOCKER_RUN) -e CONFIG_FILE=.env.stage $(IMAGE_NAME)

prod:
	$(DOCKER_RUN) -e CONFIG_FILE=.env.prod $(IMAGE_NAME)
