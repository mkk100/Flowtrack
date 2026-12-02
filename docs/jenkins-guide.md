# First local Jenkins milestone

## What Jenkins does

Jenkins schedules and records automated work. A job is a configured task.
A Pipeline describes that task as ordered stages and steps. A Jenkinsfile
stores a pipeline in source control. A build is one execution of a job.

The controller manages configuration, scheduling, and the web interface.
An agent executes work in a workspace with the tools that work requires.
This first single-user local exercise uses the built-in execution node.
A later step will use an agent with Node and Python for FlowTrack builds.
Containerizing Jenkins does not automatically give it your Mac's installed tools.

## Start and unlock

The Compose ci profile makes Jenkins opt-in. From the project root:

```bash
docker compose --profile ci up -d jenkins
docker compose --profile ci ps jenkins
```

Open http://localhost:8080 and wait for the unlock screen. In your own terminal:

```bash
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

Enter that password directly in the local Jenkins page. Keep it out of chat,
commits, and screenshots. Select Install suggested plugins, create your own
administrator account, and use http://localhost:8080/ as the instance URL.
The suggested plugins include Pipeline support.

Jenkins is bound to the Mac's loopback interface. Its jobs, configuration,
and build records persist in jenkins_home. This setup gives it no Docker
socket mount and no privileged mode. Docker access is a separate later topic:
permission to control Docker can grant extensive control of its host environment.

## Run your first pipeline

In Jenkins, select New Item, name it flowtrack-first-pipeline, select Pipeline,
and confirm. In the Pipeline section, choose Pipeline script and paste:

```groovy
pipeline {
    agent any

    stages {
        stage('Check runner') {
            steps {
                echo 'Jenkins is running my pipeline'
                sh 'pwd'
            }
        }
        stage('Next step') {
            steps {
                echo 'The previous stage succeeded'
            }
        }
    }
}
```

Save, select Build Now, open the build, and read Console Output.
Expect the working directory, both messages, and Finished: SUCCESS.

- pipeline is the declarative pipeline definition.
- agent any requests an available execution node.
- stages groups named parts of the job.
- stage gives a part a name in the UI.
- steps contains the work to execute.
- echo writes a Jenkins message; sh runs a command on the execution node.

Demonstrate failure by changing sh 'pwd' to sh 'exit 1', saving, and building
again. Expect Finished: FAILURE and the Next step stage to be skipped.
Restore sh 'pwd' and build again to recover. This exercises stage ordering
and exit codes without deploying or changing application data.

The first pipeline verifies the Jenkins runner. FlowTrack source checkout,
dependency installation, real tests, and application builds are the next
milestone. There is currently no application test script in either package.
We will not label a syntax check or an echo as an application test.

## Connect the pipeline to FlowTrack

After the first success/failure exercise, switch from a script saved in the
Jenkins UI to the Jenkinsfile in this repository. This file defines explicit
checkout and workspace verification stages. Git was verified in the Jenkins
container. A build identifies its source by printing the full commit ID.

The Jenkinsfile must be committed and pushed to devops-learning before Jenkins
can load it from GitHub. Local edits are not automatically visible to Jenkins.
Push the learning branch when you are ready. This step does not change production.

In the job's Configure page:

1. Under Pipeline, select Pipeline script from SCM.
2. Select Git as the SCM.
3. Use https://github.com/mkk100/Flowtrack.git as the repository URL.
   The local remote uses the repository's older DeepWorkSocial name.
4. Set Branch Specifier to */devops-learning.
5. Keep Script Path as Jenkinsfile, then save and select Build Now.

For a public repository, leave credentials unset. If Git reports that the
repository is private, configure read-only repository credentials in Jenkins.
Do not put a token in the URL or the Jenkinsfile.

Verify Console Output includes Checkout source, the full Git commit ID,
the workspace confirmation message, and Finished: SUCCESS. Compare that ID
with the commit you pushed. Jenkins loads the pipeline and checks out code
from GitHub, not from the open files on your Mac.

checkout scm uses the source-control settings from the job. skipDefaultCheckout
turns off declarative Pipeline's implicit checkout so the explicit stage does
the work once. test -f checks whether a file exists and returns nonzero if it
does not. These file checks verify the workspace, not application functionality.

If Jenkins cannot find the Jenkinsfile, first check whether that file is pushed
on the configured branch and whether Script Path matches its filename.

Use Build Now to load the Jenkinsfile initially. Automatic polling is described below.

## Start builds automatically after a push

The job originally had no automatic trigger. Jenkinsfile now contains:

```groovy
triggers {
    pollSCM('* * * * *')
}
```

This lab schedule checks the configured Git branch every minute. It starts a
build only if Jenkins detects a source change. A commit on your Mac must be
pushed to devops-learning before this Jenkins job can detect it.

Commit and push this Jenkinsfile update, then select Build Now once. Jenkins
registers the polling schedule when it executes the updated pipeline.
After that, push a new comment change and allow a minute or two for polling
and scheduling. Jenkins and Docker Desktop must remain running.

Check the job's Git Polling Log (or Polling Log) if no build starts. Confirm
it is polling devops-learning, inspect network or credentials errors, and
compare the latest pushed commit with the last built revision.
An automatically triggered build should show Started by an SCM change
in Console Output.

Polling is Jenkins asking GitHub for changes on a schedule. A webhook is
GitHub notifying Jenkins of an event. This local setup uses polling, so
GitHub does not need inbound access to the Mac's loopback-only Jenkins port.

## Install dependencies and validate the source

The learner verified that Jenkins and the local checkout reported the same
commit ID. The next version of Jenkinsfile adds tool checks, backend dependency
installation, backend syntax/schema validation, and Python syntax/CLI checks.

The original Jenkins image has Git, but has no Node, npm, or Python.
jenkins/Dockerfile creates our learning image with Node 22 and npm from the
official Node image, plus Python and OpenSSL installed through apt.
The FROM ... AS node and COPY --from=node instructions reuse files from a
separate image stage. This image contains the build tools. FlowTrack source
still comes from the job's checkout.

For this single-user local lab, steps continue to run on the built-in node.
Controller configuration and build execution share one container here.
The controller schedules and records work; an execution agent needs the tools
to perform it. A dedicated agent is the later way to separate those duties.

From the project root, rebuild and recreate only the learning Jenkins service:

```bash
docker compose --profile ci up --build -d jenkins
```

The existing jenkins_home volume retains your login, plugins, and jobs.
Wait for http://localhost:8080 to return. Then commit and push the changed
Jenkinsfile, Compose file, and jenkins/Dockerfile on devops-learning and run
Build Now. Pipeline configuration remains Pipeline script from SCM.

Read each new stage's output:

| Stage | Evidence |
| --- | --- |
| Check build tools | Node, npm, and Python versions |
| Install backend dependencies | npm ci succeeds and generates the Prisma client |
| Validate backend | Node accepts the JS syntax and Prisma accepts the schema |
| Validate Python utility | Python compiles the script and its help command runs |

dir('backend') selects the backend directory for nested commands.
The stage environment supplies a placeholder DATABASE_URL so Prisma can validate
the schema. Validation does not create tables or connect to a database.
This pipeline does not supply production credentials.

The Express backend is plain JavaScript. It has no separate compilation/build
script or test script. Dependency installation generates its Prisma client.
These stages validate the source and tools. The Python behavioral tests below
are the next check. API behavior tests, image packaging, and deployment are
subsequent milestones.

Verification for this change: the learning image built successfully. The agent
ran the same install and validation commands as the jenkins user in a temporary
container using selected source files, then recreated the Jenkins service with
its existing home volume. Running the updated Jenkinsfile as a job still requires
pushing this revision and selecting Build Now.

npm ci reported 11 dependency vulnerabilities (1 moderate, 9 high, 1 critical)
while returning success. This stage does not enforce a vulnerability policy.
Dependency remediation is separate work and may require application changes.

Troubleshooting: node: not found means the execution node lacks the tools,
often because the old Jenkins image is still running. Rebuild the service.
An npm ci error belongs to dependency installation. A Prisma validation error
belongs to the schema/configuration stage. Start with the failing stage's output.

## Run behavioral tests

scripts/tests/test_health_check.py tests the real Python CLI against a temporary
HTTP server on a free loopback port. It uses unittest from the standard library,
so no additional packages or Jenkins image changes are needed.

```bash
python3 -m unittest discover -s scripts/tests -v
```

The five cases verify HTTP success, HTTP failure, a timeout, recovery after a
temporary HTTP 503, and a missing URL argument. Each test asserts the script's
exit status and relevant output. These tests do not use the FlowTrack database.

Jenkinsfile runs the same command in Test health checker. A failing assertion
makes unittest exit nonzero, which fails the Jenkins shell step and build.
Failures here indicate a problem with the probe or the test environment,
not evidence that FlowTrack's API failed.

The suite passed on the Mac and in the Jenkins learning image. Push the
Jenkinsfile and test file to run it in the job. With polling already activated,
the push should start a build. Otherwise use Build Now.

For a local failure exercise, temporarily change the expected exit code from
1 to 0 in test_http_error_returns_failure and run the suite. You should see
FAILED and a nonzero process status. Restore the expected value to 1 afterward.
This demonstrates how an assertion becomes a CI failure.

## Useful lifecycle commands

```bash
docker compose stop jenkins
docker compose --profile ci up -d jenkins
```

Stopping the service preserves its home volume. Do not use down -v.
Jenkins logs may include its initial password, so inspect them privately.

## Connection to your experience

Your Harris Jest pipeline already gave you experience with a delivery check.
Jest executes tests and reports a result. Jenkins can schedule that command,
show its output, and stop later stages when it fails.

Checkpoint: explain why printing an error and returning exit 0 would let a
normal shell stage succeed. Then show a successful and a failed build.

References:
- https://www.jenkins.io/doc/book/installing/docker/
- https://www.jenkins.io/doc/book/pipeline/getting-started/
