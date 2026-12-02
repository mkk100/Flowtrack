# FlowTrack Docker lab

This milestone runs the Express API and a separate local MySQL database.
The Next.js frontend and Clerk-dependent user flows are still a later step.
The demo database passwords in Compose are disposable local settings.

## Build and start

Open Docker Desktop and wait for its engine. From the project root:

```bash
docker compose up --build -d
docker compose exec api ./node_modules/.bin/prisma db push --skip-generate
./scripts/health-check.sh http://localhost:4001/
echo $?
```

The first command builds the API image and starts both services in the
background. Compose waits for a successful database query before starting
the API. The second command creates tables in the local database from the
Prisma schema. --skip-generate reuses the client generated during the image
build instead of attempting to rewrite installed files as the runtime user.
There is no migration history in this checkout, so this
exercise uses db push. Versioned migrations are a later delivery topic.

The health check should print "test ok" and exit 0. It verifies HTTP reachability,
not a database query. A schema command succeeding is separate database evidence.

Compose supplies DATABASE_URL directly. It does not load backend/.env into
the API. No Clerk secret is supplied, so Clerk administrative operations
such as deleting an account are outside this exercise.

## How the Dockerfile works

| Instruction | Effect |
| --- | --- |
| FROM node:22-bookworm-slim | Start from an image containing Node 22 and a small Debian Linux filesystem. |
| WORKDIR /app | Create and select the image's working directory. Later relative destinations and the startup command use it. |
| RUN apt-get update ... | Fetch package indexes, install OpenSSL for Prisma, and remove the downloaded index files. This happens during the build. |
| COPY package.json package-lock.json ./ | Copy the npm dependency definitions into /app. |
| COPY prisma/ ./prisma/ | Copy the schema before npm's postinstall script runs prisma generate. |
| RUN npm ci | Install locked dependencies and generate the Prisma client. This does not create database tables. |
| COPY index.js ./ | Add the application code after installing dependencies. |
| USER node | Use the base image's unprivileged user for runtime. Earlier package installation runs as root. |
| EXPOSE 4000 | Record the intended container port. The Compose ports mapping publishes it on the Mac. |
| CMD ["node", "index.js"] | Start Express when a container starts. The array runs Node directly, allowing it to receive container stop signals. |

Backslashes continue a shell command over several lines. The && operators
run each command only if the previous one succeeded. Combining package
installation and cleanup in one RUN avoids retaining the index files in
an earlier image layer.

apt-get update refreshes Debian's package catalog. install -y accepts the
installation prompt; --no-install-recommends skips optional packages.
rm -rf /var/lib/apt/lists/* removes the downloaded catalogs inside the image
during the build. It does not run against your Mac's filesystem.

Docker caches build steps. Editing only index.js lets a subsequent build
reuse the npm installation. Changing a manifest or the schema reruns it.
The build context is ./backend. COPY sources are relative to that directory.
backend/.dockerignore excludes .env, .env.*, and node_modules so secrets and
Mac-specific dependencies are excluded from the context.

## Addresses and configuration

- From your Mac, the API is http://localhost:4001.
- Inside the API container, Express listens on 4000.
- The API reaches MySQL at db:3306 using Compose's service-name DNS.
- localhost inside a container refers to that container itself.
- MySQL has no published host port in this configuration.
- A future browser-side frontend must use a URL reachable from the browser.
  The hostname db is only available within the Compose network.

## Inspect and troubleshoot

```bash
docker compose ps -a
docker compose logs --tail=50 api
docker compose logs --tail=50 db
docker compose logs -f api
docker compose exec api sh
```

ps -a includes stopped containers. Logs show the processes' standard output
and standard error. With logs -f, Ctrl+C stops following the logs while
containers keep running. With exec, type exit to leave the shell.
exec requires a running container; use logs first if the API exited.

If Docker reports a missing socket, check Docker Desktop and docker info.
If startup reports that host port 4001 is occupied, identify the listener:

```bash
lsof -nP -iTCP:4001 -sTCP:LISTEN
```

An earlier docker run may still occupy that port. Inspect docker ps before
deciding which service to stop.

If Prisma reports a connection error, inspect db's status and logs before
changing the connection string. Remember that its hostname is db here.
If a build fails, read the failing build step; container logs will not exist
for an image that never finished building.

Local failure exercise: stop the API, try the health check, inspect its
status, and recover it:

```bash
docker compose stop api
./scripts/health-check.sh http://localhost:4001/
echo $?
docker compose ps -a
docker compose start api
```

Expected result: the probe fails while the API is stopped and succeeds
after recovery. This exercise simulates unavailability, not an application crash.

## Data persistence

MySQL writes database files to /var/lib/mysql. The named mysql_data volume
stores those files outside the container's writable layer. Compose reattaches
the same volume when the database container is recreated under the same
project name. Its Docker volume name is flowtrack-learning_mysql_data.

Inspect that volume:

```bash
docker volume inspect flowtrack-learning_mysql_data
```

Ordinary stop/start or the following commands preserve it:

```bash
docker compose down
docker compose up -d
```

Do not add -v to down for this lab: that would delete the database volume.
A named volume is persistent storage, not a backup.

## What to explain back

1. Why must the Prisma schema be copied before npm ci?
2. Why does the API connect to db:3306 while your Mac connects to localhost:4001?
3. Where are the database files after the MySQL container is recreated?

Instruction reference: https://docs.docker.com/reference/dockerfile/
Startup ordering: https://docs.docker.com/compose/how-tos/startup-order/
Volume reference: https://docs.docker.com/engine/storage/volumes/
