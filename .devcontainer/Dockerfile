FROM mcr.microsoft.com/devcontainers/python:3.12

RUN apt-get update && apt-get install -y --no-install-recommends \
    cargo golang-go cmake build-essential nodejs npm \
    && rm -rf /var/lib/apt/lists/*

USER vscode
WORKDIR /workspaces/UltraF-API
