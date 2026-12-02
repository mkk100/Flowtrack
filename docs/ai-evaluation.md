# AI evaluation

Pre-Python/Jenkins notes were requested as a concise reference. The agent
checked the current Dockerfile, Compose configuration, health script, and
progress notes before writing docs/devops-fundamentals.md. The notes distinguish
previously verified startup checks from pending persistence and user-save
exercises. No new runtime verification or learner mastery is claimed.

| Problem and context | Suggestion | Validation and risks | Outcome and lesson |
| --- | --- | --- | --- |
| Find the timer requests during the repository audit | Search with ripgrep. | The command worked in the agent shell. The learner's zsh reported that the command was missing. | Switched to macOS grep and verified the matches. Check tool availability in the shell where the learner works. |
| Practice a repeatable save check without a development database | Put the previous JavaScript predicate into a Node script and use its result as the exit code. | The learner observed both predicate results with sample data. This exercise uses fixtures and cannot verify a deployed API. | Use the script to practice the relationship between data, printed output, and process status. Learner verification of the saved script is pending. |
| Distinguish an unreachable service from a missing HTTP route | Hold the route fixed and change the port, then hold the port fixed and change the route. | The agent verified HTTP 200 on port 4000. The learner reported curl exit codes 0 and 7 across the two ports. | A connection failure occurs before there is an HTTP status. Use curl's fail flag when HTTP errors should also fail a script. |
| Fix the learner's first Bash health check | Pass one URL to curl per invocation and remove the trailing echo. | Ran the corrected script on the local API: the root returned 0, a missing route returned 22, and an unused port returned 7. | A caller can now rely on the exit code. A successful echo at the end of the original script masked curl failures. |
| Explain the backend Dockerfile and enable a Compose learning environment | Annotate the existing Dockerfile, add API and isolated MySQL services, and save usage and troubleshooting commands. | Compose config and API build passed. MySQL became healthy, Prisma db push succeeded against db:3306/flowtrack_dev, and the host probe returned test ok. | Local API and schema startup are verified. Frontend/Clerk flows and volume recreation remain untested. The runtime reuses the build-time Prisma client via --skip-generate. |
