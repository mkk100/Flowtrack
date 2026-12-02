# FlowTrack learning progress

| Skill | Status | Evidence |
| --- | --- | --- |
| Match a timer session by post ID and duration | Understood the concept | Reproduced both true and false with sample work logs. |
| Inspect command exit codes | Implemented with guidance | Used `echo $?` after curl and reported 0 and 7 for the same route on different ports. |
| Write a Bash API health check | Implemented with guidance | Wrote the curl calls. The agent adapted them into a single URL-driven script and verified exit codes 0, 22, and 7. |
| Run a Jenkins pipeline | Not started | Discussed how Jenkins reads the result of a shell step. |
| Run API and MySQL with Compose | Implemented with guidance | Agent built the API, started Compose, created local tables with Prisma, and verified HTTP success on port 4001. Learner rerun pending. |
| Explain Dockerfile, networking, and volumes | Not started | Annotated Dockerfile and added docs/docker-guide.md. Explanation and troubleshooting exercises await learner demonstration. |
