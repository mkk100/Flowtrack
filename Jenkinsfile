// Load this file using the job's "Pipeline script from SCM" setting.
pipeline {
    // Use the local Jenkins execution node for this initial checkout exercise.
    agent any

    options {
        // Make the checkout explicit in the stage below instead of doing it twice.
        skipDefaultCheckout(true)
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
    }
}
