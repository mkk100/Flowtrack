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
