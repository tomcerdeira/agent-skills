---
name: remote-verify
description: Verify a user-visible change in a logged-in Chrome that runs on the owner's own always-on Linux machine, reached over SSH, not on the Mac. Same proof as browser-verify, but the browser uses none of the Mac's memory and costs nothing. One check at a time. Use when the user says "remote-verify", "verify on the remote machine", "check it on the linux box", or wants a browser check that does not load the Mac. Do not use for many checks at the same time (use a cloud sandbox skill), or for a dev server that listens only on the Mac's localhost (use browser-verify).
---

# Remote verify

This is `browser-verify` with the browser on another machine. Read `browser-verify` for what counts as proof. This file covers only the remote parts.

The machine is the SSH host `verify-box`. It is an alias in the Mac's `~/.ssh/config`. Run every command from the Mac.

## Step 0. Check the deployment and the machine

- Same as `browser-verify` Step 0. Confirm the deployment you test has the commit you verify.
- Check that the machine answers: `ssh -o ConnectTimeout=8 verify-box true`. If it fails, stop. Report the change as not verified and say the machine was offline.

## Step 1. Take the lock

The machine has one screen, one Chrome and little memory. Only one check runs at a time.

```bash
ssh verify-box 'mkdir /tmp/remote-verify.lock'
```

- If `mkdir` fails, another check is running. Wait for it, or use another way to verify.
- A lock older than one hour is stale. Check its age with `ssh verify-box 'stat -c %y /tmp/remote-verify.lock'` before you remove it.

## Step 2. Get a link the machine can open

- Production needs nothing.
- A preview behind a login on the hosting platform needs a share link. On Vercel, make it with the connector tool `get_access_to_vercel_url` and open the full URL with `_vercel_share` once. After that, plain paths on the same host work.

## Step 3. Start Chrome

```bash
ssh verify-box '~/agent-chrome.sh'
```

It prints `ready` or `already-running`. Chrome runs on the machine's screen with the profile `~/chrome-verify-profile` and a debug port on `127.0.0.1:9222`. Leave Chrome running when you finish. The profile holds the login.

## Step 4. Drive the flow

Run each `agent-browser` command over SSH. The path is explicit because a non-interactive SSH shell does not load the user's `PATH`.

```bash
ssh verify-box "~/.local/bin/agent-browser --cdp 9222 open '<url>'"
ssh verify-box "~/.local/bin/agent-browser --cdp 9222 set viewport 1400 900"
ssh verify-box "~/.local/bin/agent-browser --cdp 9222 snapshot -i"
ssh verify-box "~/.local/bin/agent-browser --cdp 9222 screenshot ~/rv-shot.png"
scp verify-box:rv-shot.png <local path>
```

- Clear the request log before the flow, because Chrome keeps it from earlier checks: `ssh verify-box "~/.local/bin/agent-browser --cdp 9222 network requests --clear"`.
- Check the login first. Open the app and read the URL and title. If you land on a sign-in page, the saved login has expired. Go to "When the login has expired".
- The rules of `browser-verify` Steps 2 and 3 apply. Drive the path that changed and its sibling paths. Take screenshots. Cross-check stored data from the Mac.
- The profile is the owner's real account. Never click by text. Take `snapshot -i` and click a ref you checked. Never log out, change credentials, or do a destructive account action.
- Wait for a condition, not for a time: `wait <selector>`, `wait --text <text>` or `wait --load networkidle`.
- The owner can watch the screen over VNC. Get the host name with `ssh -G verify-box | grep '^hostname '`, then run `open vnc://<host>` on the Mac.

## More things you can check

Run these through `ssh verify-box "~/.local/bin/agent-browser --cdp 9222 ..."` after the page loads. None is required.

- `network requests` lists each request with method, URL, type and status. Look for 4xx and 5xx behind a page that looks fine.
- `errors` shows page errors. `console` shows console logs.
- `record start ~/rv-run.webm`, then `record stop`, records a video. It needs `ffmpeg` on the machine. If it is missing, say so and go on with screenshots.

The machine is old and slow. Never report a speed number from it.

## Step 5. Clean up

Do this always, also when the check failed.

```bash
ssh verify-box "~/.local/bin/agent-browser --cdp 9222 open about:blank"
ssh verify-box 'rm -f ~/rv-shot*.png ~/rv-run.*; rmdir /tmp/remote-verify.lock'
```

## When the login has expired

An agent cannot sign in. Clean up, do not report the change as verified, and give the owner these steps:

1. Run `ssh verify-box '~/agent-chrome.sh'`.
2. Open the screen with `open vnc://<host>` from Step 4.
3. Sign in to the app in that Chrome window. Close nothing.

## Set up a new machine

Do this once per machine. It needs Linux with a desktop session, Google Chrome, Node and SSH access from the Mac.

1. Add a `Host verify-box` block to the Mac's `~/.ssh/config` with the machine's `HostName` and `User`.
2. Install the browser tool: `ssh verify-box 'npm config set prefix ~/.local && npm i -g agent-browser'`.
3. Copy the start script: `scp scripts/agent-chrome.sh verify-box:agent-chrome.sh && ssh verify-box 'chmod +x ~/agent-chrome.sh'`.
4. Test Step 3 and Step 4 with a public page.
5. The owner signs in once, as in "When the login has expired".

Keep the debug port on `127.0.0.1`. Anyone who reaches it controls the logged-in account without a password. Never copy a secret, a token or an agent login to the machine for this skill.

## Report

Same as `browser-verify`: what you drove, on which deployment or SHA, what you saw with proof, and what you did not cover. Add two lines:

- `Ran on: verify-box, lock released.`
- The local paths of the screenshots or video you copied out.
