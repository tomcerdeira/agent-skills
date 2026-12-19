---
name: preview
description: Get a working preview for a branch and give the user its link. Finds the preview of each PR, connects a frontend preview to the backend preview of the same work, deploys a backend preview by CLI when the repo has no automatic one, and proves the wiring with a real request. Use when the user asks for "the preview link", "the latest preview", "connect the preview of the frontend to the preview of the backend", or wants to try a branch before it merges.
---

# Preview

A preview link is only useful when it runs the branch's code and talks to the right backend. A green build proves neither. This skill ends with links the user can open, plus proof of what each one runs.

Hard rules: never deploy to production. Never point a preview at a production database for writes. Never print a secret or put one in a command string that the shell can echo. Every `vercel` command names its project and scope. Do not rely on the current directory.

## Inputs

- **PRs.** Default: the current branch's PR, plus the PRs its body lists under "Related". One piece of work can span a frontend repo and a backend repo.
- **What the user wants to try.** One line. It decides which services need a preview and what the proof request is.

If the repo has a preview wiring document (look in `AGENTS.md` and the docs folder), read it before you deploy anything. It holds the traps.

## 1. Find what already exists

For each PR, check the deployments of its head commit with the script next to this skill. It is read-only and calls only `gh`.

```
scripts/preview-check "<owner>/<repo>" <n>
scripts/preview-check "<owner>/<repo>" <n> "<url>"
```

It prints one JSON object: `head_sha`, each deployment of that commit with its newest `state` and `url`, and a `verdict`. Exit 0 means `ready`, 1 means any other verdict, 2 means a usage or `gh` error. Act on the verdict:

- `ready`: a deployment of the head commit succeeded. `url` is its link.
- `building`: the build still runs. Wait, then run the script again. Do not report the link yet.
- `failed`: the build failed. Report it with its build log.
- `no-preview`: no deployment exists for the head commit. Either GitHub has not picked up the push yet or the repo has no automatic preview. Run the script once more after a minute. If it still says `no-preview`, go to step 3 for that service.

`ready` means at least one deployment succeeded. When one repo deploys several projects, pick your service's entry in `deployments` by `environment` and read its own `state` and `url`. A failed sibling can hide behind a `ready` verdict.

The script filters by `sha`, not by branch name. A branch filter returns deployments of other commits. Never retype the lookup by hand.

Before you test or hand over a link, pass it as the third argument and read `url_matches_head`. The exit code follows the verdict only, so a `false` there still exits 0. GitHub records the immutable deployment URL, so a branch alias returns `false` even when it serves the head commit. Check an alias with `vercel inspect "<alias>"` instead. A matching commit proves which code the link runs. It does not prove the app works. Step 5 does that.

If the user only asked for the link and the change needs no other service, report the link now and stop.

## 2. Decide what must be wired

A frontend preview calls whatever API its build-time variables name. By default that is often production or a shared preview, not the backend branch of this work. List the chain for this change: the frontend, the API, and any service the API calls that this work also changes. Deploy each service before the one that calls it.

Before you use any existing backend alias, check its age: `vercel inspect "<alias>"` and read `created`. A branch alias can be months old and still answer `/health`. If it predates the branch's last commit, it does not run this work.

## 3. Deploy a backend preview when none exists

- Prefer a remote build: `vercel deploy` from the repo root with the project selected by `VERCEL_PROJECT_ID` and `VERCEL_ORG_ID`. A local prebuilt upload can pack binaries for the wrong platform.
- A CLI deploy does not get branch-scoped variables. `vercel env add ... --git-branch` only reaches deployments that GitHub triggers. Pass what the deployment needs with `--env` for runtime values and `--build-env` for build-time values.
- A file from `vercel env pull --environment=preview` is not what a deployment gets. It merges every branch's values. Find the keys that exist only as branch rows with `vercel env ls preview` and pass those.
- When a value is missing, get it yourself first. Try every CLI and MCP that can read it. Only when none can, give the user the command to set it. Never ask for the value.
- Read values with `grep '^NAME=' "<file>" | cut -d= -f2-`. Never `source` an env file. A URL with `&` in it breaks the assignment and the variable ends up empty.
- Wait for `READY`. Record the immutable URL, the deployment id, and the commit from `vercel inspect "<deployment url>"`. A CLI deploy creates no GitHub deployment, so `preview-check` keeps saying `no-preview` for it. `vercel inspect` is the check here.
- If the user wants a stable name, set it yourself: `vercel alias set "<deployment url>" "<alias>"`. Aliases do not move on their own for CLI deploys.

## 4. Point the frontend at it

Set the frontend's API variable for this branch only, then rebuild. Public build-time variables are baked in at build, so a new value needs a new build.

```
vercel env add "<NAME>" preview "<branch>" --value "<backend url>" --yes --force --non-interactive </dev/null
```

Then trigger a new GitHub build of the branch, with an empty commit or a redeploy of the latest branch deployment. Read the new preview link with `preview-check` as in step 1. An empty commit changes the head, so the verdict covers only the new build. A redeploy keeps the head, so the old build still counts as `ready`. After a redeploy, read the first entry of `deployments`, which is the newest, and wait until its `state` is `success`.

Use the backend's immutable URL or an alias you set in step 3. Do not use an alias you did not check.

## 5. Prove the wiring

- From the frontend preview, run the flow the user wants to try. Use the `browser-verify` skill. Check in the browser's request list that requests go to the backend preview's host.
- Send one real request to the changed backend route and read the answer. `/health` and `/ready` pass on deployments that cannot serve the feature.
- If the flow writes data, confirm which database took the write. State its name. Do not print its connection string.
- When you read the preview's runtime logs, turn relative times into UTC once. If the log provider rejects the window as outside the plan's retention, do not repeat the call or nudge the window. Note the rejected window. If the error offers a window that still covers the event, use it. Otherwise query the team's log or metrics store, or report that the logs are gone. Never pass recent logs off as the event's logs.

## 6. Report

One line per service: `<service>  <preview url>  <commit sha>  <how it was deployed>`. Then:

- `Wired: <frontend url> calls <backend url>`, with the request you used as proof.
- A numbered list of steps the user should do to try it.
- What you did not verify.
- Every temporary thing you made: branch variables, aliases, database branches. `ship-pr` removes them at merge, so they must be listed.
