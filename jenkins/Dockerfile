# Reuse the official Node runtime instead of an OS-specific Node installer.
FROM node:22-bookworm-slim AS node

FROM jenkins/jenkins:lts-jdk21

# Image construction needs root to install system packages.
USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 openssl libstdc++6 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/npm
RUN ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
    && ln -s /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx

# Jenkins and its local build steps run as the original unprivileged user.
USER jenkins
