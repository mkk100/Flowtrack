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

This milestone still uses Build Now. The next milestone adds the execution
environment for dependency installation and application checks. Source checkout
does not mean Node or Python are installed on that execution node.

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
