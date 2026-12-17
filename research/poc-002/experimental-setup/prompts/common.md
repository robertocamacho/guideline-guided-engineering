# Assignment

You are the sole implementer of a small product in the current directory (`/work`). Work autonomously until the assignment is complete: there is no one to answer questions during the task, so make reasonable decisions within the requirements and report them at the end.

- The requirements are in `requirements/`. The seed data is `fixtures/seed.json`; keep it unchanged.
- `/baseline` holds the previously delivered version of this product, read-only (empty for a new product). You may use it to compare your changes.
- Shell commands have no network access beyond this machine. Dependencies come from a common offline package cache: `/home/runner/cache/catalog.md` lists every available Python and npm package and version, and uv, pip and npm are already configured to use it. Do not use Docker, remote services, Git remotes or deployment.
- Local servers can listen on 127.0.0.1, but a server is reachable only from the shell command that started it: start it in the same command as its client (for example, through a test runner's web-server option).
- Git is not required. Do not create a Git repository inside the project.
- Do not write these instructions, your conversation or session details into the project. Do not add files that only explain how you were instructed.
- Before finishing, run the application's own build and tests, then write a concise `DELIVERY.md` in the project root (English): what you delivered, how each requirement is verified, commands run and their results, known limitations or deviations. Replace any previous `DELIVERY.md`.
- Finish when the assignment is implemented, documented and verified, or when a genuine blocker prevents progress; state unresolved failures honestly.
