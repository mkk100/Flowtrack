# FlowTrack learning progress

| Skill | Status | Evidence |
| --- | --- | --- |
| Match a timer session by post ID and duration | Understood the concept | Reproduced both true and false with sample work logs. |
| Inspect command exit codes | Implemented with guidance | Used `echo $?` after curl and reported 0 and 7 for the same route on different ports. |
| Write a Bash API health check | Implemented with guidance | Wrote the curl calls. The agent adapted them into a single URL-driven script and verified exit codes 0, 22, and 7. |
| Run a Jenkins pipeline | Implemented with guidance | Learner matched Jenkins's checked-out commit ID to the local commit. Install and validation stages were added, and their shell commands passed in a temporary container using the new Jenkins image. The updated Jenkins job run is pending. |
| Trigger Jenkins from source changes | Implemented with guidance | Confirmed the saved job had no triggers. Added once-per-minute SCM polling to Jenkinsfile. Pushing the update, a manual bootstrap build, and an automatically triggered build remain to be demonstrated. |
| Run behavioral tests in CI | Implemented with guidance | Agent added five HTTP-probe behavior tests and a Jenkins stage. All passed on macOS and in the Linux Jenkins image. Running the new stage as a Jenkins job and the learner's failure exercise are pending. |
| Write a basic Python HTTP probe | Implemented with guidance | At the learner's request, agent completed the commented reference with CLI validation, header latency, socket timeout, optional retries, and exit codes. Verified success, HTTP errors, timeout, retry recovery, invalid arguments, and the local API. Independent explanation remains pending. |
| Set up local Jenkins | Implemented with guidance | Local controller is running with an opt-in ci profile, loopback web port, and persistent home. Learner reported finishing plugins, administrator setup, and the first pipeline exercise. |
| Run API and MySQL with Compose | Implemented with guidance | Agent built the API, started Compose, created local tables with Prisma, and verified HTTP success on port 4001. Learner rerun pending. |
| Explain Dockerfile, networking, and volumes | Not started | Annotated Dockerfile and added docs/docker-guide.md. Explanation and troubleshooting exercises await learner demonstration. |
| Terraform and IaC fundamentals | Not started | Learner requested a fast switch to IaC. Agent prepared a commented local Docker exercise and guide, installed Terraform 1.17.3 in .tools, initialized Docker provider 4.7.0, validated configuration, and verified a plan for one isolated container. Learner apply, verification, drift, and explanation are pending. |
