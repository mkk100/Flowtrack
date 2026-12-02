# FlowTrack notes before Python and Jenkins

Read this once for the concepts. Keep the commands as a reference.
Commands below assume you are in the DeepWorkSocial project root.

## 1. What we are building

DevOps improves how a team builds, releases, operates, and recovers software.
An entry-level engineer should be able to explain a change, check it, inspect
a failure, and help restore service.

```text
Code → Git → Build → Test → Package → Release → Deploy → Monitor → Recover
```

- Build prepares runnable output, such as a Next.js build.
- Test checks behavior against an expectation.
- Package bundles an application and dependencies, such as a Docker image.
- Release identifies an approved version. Deploy puts a version into an environment.
- Monitor observes the running service. Recover restores working service after a failure.

Development is where you edit. Testing uses controlled inputs and isolated data.
Staging runs a release candidate for verification. Production serves real users.
Each environment needs its own appropriate configuration and data.

## 2. FlowTrack's architecture

```text
Browser / Next.js → Express API → Prisma → MySQL
       ↕
     Clerk

Current Compose lab
Mac localhost:4001 → api container:4000 → db container:3306
                                            ↓
                                 mysql_data volume
```

Compose currently runs the API and MySQL. The frontend and Clerk integration
are pending. The lab uses a separate local database with demo credentials.

- Next.js serves the UI. The timer sends HTTP requests from the browser.
- Express handles routes and calls Prisma.
- Prisma translates operations into database queries.
- Clerk handles identity. A Clerk webhook creates the corresponding FlowTrack user.
- The timer creates a post, then a work log in two separate requests.
  One can succeed while the other fails. Its success alert currently appears
  even after a caught error. This behavior has been identified and awaits a fix.

The API's GET / returns "test ok" without querying MySQL. It proves the API
answered. To verify a saved session, read work logs back and match both the
new post ID and expected minutes. An older 25-minute log proves nothing about
the session you just submitted.

## 3. Shell, processes, and HTTP

Your Mac terminal uses zsh. The health-check script uses Bash.
Linux containers have their own filesystem and processes. Docker Desktop
runs their Linux environment through a VM on macOS.

| Concept | Remember |
| --- | --- |
| Path | scripts/health-check.sh is relative to your current directory. /app is an absolute path inside the container. |
| Process | A running program with a PID. Restarting it usually gives it a new PID. |
| Signal | TERM requests termination. Programs can use it to perform cleanup. Verify a PID before stopping it. |
| Environment variable | A value provided to a process, such as DATABASE_URL. Child processes inherit exported variables. |
| Standard streams | stdin is input, stdout is normal output, stderr is diagnostic output. |
| Exit code | 0 means the command reports success. Nonzero means it reports a failure. Meaning depends on the command. |
| HTTP status | A response from the server, such as 200, 404, or 500. A connection failure has no HTTP response. |
| Port | Identifies a listening service on an address. |
| DNS | Resolves a name such as db to an IP address. |
| HTTP / HTTPS | HTTPS adds TLS encryption and server authentication. Our local Express server uses HTTP. |

```bash
pwd
ls
lsof -nP -iTCP:4001 -sTCP:LISTEN
ps -p 12345 -o pid,ppid,comm
```

Replace 12345 with an actual PID from lsof. These lsof flags work on your Mac.
Linux often also provides ss for socket inspection.

The complete health-check script behavior comes from this line:

```bash
curl -fsS --max-time 3 "$1"
```

- $1 is the script's first argument. Quoting keeps it together.
- -f makes HTTP 400+ responses fail. -s hides progress. -S preserves error messages.
- --max-time 3 bounds the whole request to three seconds.
- curl is the last command, so its status becomes the script's status.
- echo $? belongs in the calling terminal immediately after the script.
  A successful echo at the end of the script would replace its failure status.
- The script currently expects a URL argument. Usage validation is a later improvement.

| curl result | Exit code |
| --- | --- |
| Completed request, including an HTTP error when -f is absent | 0 |
| Could not connect | 7 |
| HTTP error when -f is present | 22 |
| Request timed out | 28 |

Essential shell syntax for upcoming scripts:

```bash
url="http://localhost:4001/"       # Assignment has no spaces around =
printf '%s\n' "$url"              # Expand a variable as one argument
./scripts/health-check.sh "$url"
echo $?                          # Read immediately after the command of interest
```

A pipe sends stdout to another command, as in docker compose logs api | grep Error.
The > operator writes stdout to a file, overwriting it, and >> appends.
2> redirects stderr. With &&, the next command runs only after success.

set -euo pipefail is a common Bash setting: -e exits on many command failures,
-u rejects unset variables, and pipefail propagates failures from a pipeline.
-e has exceptions in conditionals and other contexts. These settings help,
but you must still decide how to handle expected failures and preserve exit codes.

## 4. Docker

| Term | FlowTrack example |
| --- | --- |
| Docker CLI | Your docker command sends requests to the engine. |
| Engine | Builds images and manages containers. Docker Desktop must be running. |
| Image | Packaged application files, runtime, dependencies, and startup settings. |
| Container | An instance of an image, with a writable layer and isolated runtime. |
| Registry | Stores images for distribution. Base images are downloaded from one. |
| Tag | A readable image label such as dev. A tag can be moved to another image. |
| Build context | ./backend supplies the files Docker may copy during this build. |
| Compose | Describes and manages several services, networks, and volumes together. |

Each container uses the host's kernel environment, while a VM supplies a guest
OS kernel. On this Mac, Linux containers share Docker Desktop's Linux VM kernel.

The API and MySQL are separate containers so their restarts, versions, and logs
can be managed independently. One Compose command starts both.

Read backend/Dockerfile in order:

| Instruction | Purpose |
| --- | --- |
| FROM node:22-bookworm-slim | Use Node 22 on a small Debian filesystem. |
| WORKDIR /app | Set the working directory inside the image. |
| RUN apt-get ... | Install OpenSSL for Prisma at build time. -y accepts prompts; --no-install-recommends skips optional packages. Remove package indexes in the same RUN to save space. |
| COPY package.json package-lock.json ./ | Add dependency definitions. |
| COPY prisma/ ./prisma/ | Add the schema required by npm's postinstall hook. |
| RUN npm ci | Install locked dependencies and generate the Prisma client. |
| COPY index.js ./ | Add the API code after dependencies, preserving cache reuse for code-only changes. |
| USER node | Run as the image's unprivileged user. |
| EXPOSE 4000 | Document the container port. |
| CMD ["node", "index.js"] | Start Node when the container starts. |

RUN happens during a build. CMD supplies the default runtime command.
Build steps can be cached. A changed input invalidates its step and later steps.
.dockerignore excludes .env files and Mac node_modules from the build context.
An image contains the source copied at build time. After editing index.js,
rebuild and recreate the API. Restarting its old container uses the old image.

## 5. Compose networking, configuration, and storage

| Setting | Meaning |
| --- | --- |
| build: ./backend | Build the API using backend/Dockerfile. |
| image: mysql:8.4 | Use the official prebuilt MySQL image. |
| 127.0.0.1:4001:4000 | Publish container port 4000 on the Mac's loopback address at port 4001. |
| DATABASE_URL | Tell Prisma which database to use at runtime. |
| db:3306 | Resolve the database by its Compose service name on the private network. |
| depends_on with service_healthy | Wait for the database's health check before initially starting the API. |
| mysql_data:/var/lib/mysql | Store database files in a persistent named volume. |

localhost always means the environment where the caller runs. Inside api,
localhost means api. In your Mac terminal or browser, it means your Mac.
MySQL has no published host port here. Changing host port 4001 does not change
the API's internal listening port.

The MySQL health check executes SELECT 1 with the local application user.
Compose's $$ escapes a dollar sign so variable expansion happens inside the
container. Startup ordering does not recover an API automatically from a later
database outage.

Compose explicitly supplies the lab DATABASE_URL. backend/.env is excluded from
the image and is not supplied to these containers. Keep production credentials
out of images, source control, logs, and prompts.

Prisma generation creates query code for Node. Schema setup creates tables.
Our lab uses db push because this checkout has no migration history.
Versioned migrations will matter when we automate releases.

The named volume lives independently of the database container. Recreating a
container under this Compose project reattaches the volume. Ordinary down
preserves it. down -v deletes it, so do not use that option for this lab.
A volume still needs a backup and a tested restore procedure.

## 6. Commands to keep handy

```bash
# Start Docker Desktop first. Build and start in the background.
docker compose up --build -d

# Initialize a fresh LOCAL database using the already-generated Prisma client.
docker compose exec api ./node_modules/.bin/prisma db push --skip-generate

# Inspect status, recent logs, or a running container's shell.
docker compose ps -a
docker compose logs --tail=50 api
docker compose logs --tail=50 db
docker compose logs -f api
docker compose exec api sh

# Probe the API. Read the status immediately.
./scripts/health-check.sh http://localhost:4001/
echo $?

# Rebuild and recreate the API after editing its code.
docker compose up --build -d api

# Stop and start the API without rebuilding it.
docker compose stop api
docker compose start api

# Inspect persistent storage.
docker volume inspect flowtrack-learning_mysql_data

# Remove this project's containers and network, preserving the named volume.
docker compose down
```

Ctrl+C leaves logs -f without stopping detached services. Type exit to leave
an exec shell. exec requires a running container, so read logs first if it exited.

## 7. Troubleshoot in order

1. Record the symptom and the expected behavior.
2. Check docker info if the engine cannot be reached.
3. Use docker compose ps -a to identify running, unhealthy, or exited services.
4. Read that service's logs. Form a hypothesis before editing configuration.
5. Check addresses, ports, and runtime configuration without printing secrets.
6. Change one cause, then repeat the failing check to verify recovery.

| Symptom | First investigation |
| --- | --- |
| Missing Docker socket | Is Docker Desktop's engine running? |
| Address already in use | Which process or container owns the host port? Use lsof and docker ps. |
| Image build fails | Which Dockerfile step failed? Container runtime logs cannot diagnose an unfinished build. |
| API container exited | Read API logs for the startup error. |
| API answers but database work fails | Check db status/logs and the API's database address, user, and schema. |
| Edited code has no effect | Did you rebuild the image and recreate the API? |

An incident note needs only symptoms, investigation, root cause, resolution,
and prevention. Record evidence, including a successful check after the fix.

## 8. How this prepares you for Python and Jenkins

Bash is useful for joining existing commands. Python is useful for JSON,
timing, retries, validation, and richer error handling. We will start with a
small Python HTTP probe that accepts a URL, has a timeout, prints a useful
result, and returns an appropriate exit code.

Jenkins runs a configured sequence of commands and records results and logs.
A normal Jenkins shell step fails on a nonzero command exit status.
Logging "false" alone does not fail that step. Shell script structure matters
because it determines which exit status Jenkins receives.

- CI automatically checks integrated code, usually through a build and tests.
- Continuous delivery keeps a verified release ready for deployment, potentially with approval.
- Continuous deployment automatically sends passing changes to production.
- Unit tests check small pieces of behavior. Integration tests check interactions
  between components. Smoke tests quickly check essential paths after startup or deployment.

The plan is checkout → install → validate/test → build. We will add image
publishing, staging deployment, smoke checks, and recovery after that works.
Jenkins runs a saved check like the one you already wrote.

## 9. Quick self-check before moving on

Concept questions:

1. How do an image, a container, and a volume differ?
2. Why does your terminal reach the API at localhost:4001 while the API reaches
   MySQL at db:3306?
3. What does an exit code tell an automation tool?

Troubleshooting questions:

1. GET / returns 200 but saving fails. What does the response prove, and what
   would you inspect next?
2. The API container is exited. How do you investigate without exec?

Hands-on challenge: stop only the local API, observe the failed health check,
inspect status, start it again, and verify recovery. Leave the database volume intact.

Honest experience statement: "In a personal FlowTrack learning project, I used
curl and shell exit codes, inspected processes, and worked through containerizing
an Express API with a separate MySQL service in Docker Compose."
Describe agent-assisted steps as guided work. The commented Python HTTP probe
is now implemented with guidance. Running Jenkins jobs, independent incident
diagnosis, and backup restoration remain ahead.

Current evidence: the agent previously verified the image build, MySQL health,
local schema creation, and HTTP probe. Data persistence across recreation and
end-to-end user saves have not yet been verified.

## References

- [Detailed local Docker lab](docker-guide.md)
- [Progress and evidence](learning-progress.md)
- [AI assistance observations](ai-evaluation.md)
- [Dockerfile instruction reference](https://docs.docker.com/reference/dockerfile/)
- [Compose startup ordering](https://docs.docker.com/compose/how-tos/startup-order/)
- [Docker volumes](https://docs.docker.com/engine/storage/volumes/)
