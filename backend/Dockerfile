# Start with Node 22 on a small Debian Linux filesystem.
FROM node:22-bookworm-slim

# All following relative paths use /app inside the image.
WORKDIR /app

# Install the OpenSSL libraries used by Prisma's Linux engine.
# && stops this instruction if a command fails; backslashes continue the line.
# Remove package index files in the same layer to keep its size down.
RUN apt-get update \
    && apt-get install -y --no-install-recommends openssl \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency manifests first so code edits can reuse the install cache.
COPY package.json package-lock.json ./
# npm ci runs our postinstall script (prisma generate), which needs this schema.
COPY prisma/ ./prisma/
# Install the exact locked dependencies and generate Prisma's query client.
# Generating the client does not create database tables.
RUN npm ci

# Copy the API code from the backend build context.
COPY index.js ./

# Run the app as the base image's unprivileged user.
USER node
# Document the listening port. Compose publishes it to the Mac separately.
EXPOSE 4000
# Default startup command, executed when a container starts.
CMD ["node", "index.js"]
