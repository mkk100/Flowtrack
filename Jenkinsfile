// Load this file using the job's "Pipeline script from SCM" setting.
pipeline {
    // This single-user lab runs on the built-in node with our learning image.
    agent any

    options {
        // Make the checkout explicit in the stage below instead of doing it twice.
        skipDefaultCheckout(true)
    }

    triggers {
        // Local lab: check GitHub every minute and build only when SCM changes.
        // Run Build Now once after pushing this file to register the schedule.
        pollSCM('* * * * *')
    }

    stages {
        stage('Checkout source') {
            steps {
                // Uses the repository and branch configured in this Jenkins job.
                checkout scm
            }
        }

        stage('Verify workspace') {
            steps {
                // Show exactly which source revision this build is using.
                sh 'git rev-parse HEAD'
                // Each shell step fails if the expected file is missing.
                sh 'test -f backend/package.json'
                sh 'test -f backend/prisma/schema.prisma'
                sh 'test -f scripts/health-check.py'
                echo 'FlowTrack source is available in the Jenkins workspace'
            }
        }

        stage('Check build tools') {
            steps {
                sh 'node --version'
                sh 'npm --version'
                sh 'python3 --version'
            }
        }

        stage('Install backend dependencies') {
            steps {
                // dir changes the working directory for these steps.
                // npm ci installs locked versions and runs prisma generate.
                dir('backend') {
                    sh 'npm ci'
                }
            }
        }

        stage('Validate backend') {
            // A placeholder URL satisfies schema validation. No database is queried.
            environment {
                DATABASE_URL = 'mysql://ci:ci@127.0.0.1:3306/flowtrack_ci'
            }
            steps {
                dir('backend') {
                    sh 'node --check index.js'
                    sh './node_modules/.bin/prisma validate'
                }
            }
        }

        stage('Validate Python utility') {
            steps {
                // Syntax compilation and CLI startup checks, not behavior tests.
                sh 'python3 -m py_compile scripts/health-check.py'
                sh 'python3 scripts/health-check.py --help'
            }
        }

        stage('Test health checker') {
            steps {
                // Real HTTP scenarios on a temporary local server.
                // unittest returns nonzero if an assertion fails.
                sh 'python3 -m unittest discover -s scripts/tests -v'
            }
        }
    }
}
