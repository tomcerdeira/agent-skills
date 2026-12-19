# Read through the Codex CLI

Use this route when native delegation cannot run Astra with Linear access. It requires an authenticated Codex CLI with access to the Astra model, plus a Linear MCP connection or authenticated Linear CLI in the child session. The parent's browser tools may not carry over.

## Check the connection

Check access from the host that will launch the reader. Codex desktop's `codex_apps/linear` connector and a standalone `linear` MCP server have separate authentication. A successful CLI read launched inside Codex desktop does not prove that a CLI launched by Claude has Linear access.

Use `codex mcp list` to identify the configured Linear server and its authentication status. If it needs login and the parent can read Linear with its own tools, skip the login and let the parent read the ticket. Otherwise use `codex mcp login <server-name>` with the actual configured name. Start the login when permitted and let the user complete browser authorization. Do not install a Linear CLI just to work around an unsigned-in MCP server.

After login, have Astra perform a bounded read through that specific connection. Verify which connector handled the read; success through the desktop connector does not validate the standalone server. Report only the host and connection actually tested.

If the user supplies ticket text or screenshots instead, pass them to Astra and label the result as based on supplied material. Do not claim to have read the live ticket, comments, or linked context that was not supplied.

## Run the reader

Check `codex exec --help` for supported flags. Create a private temporary directory outside the repository. Save the reader assignment from `SKILL.md`, the issue URL, and relevant user context in `reader-prompt.md` there.

Set `REPO_DIR` to the verified absolute project path and `SCRATCH_DIR` to the temporary directory, then run:

```sh
codex exec \
  --model gpt-6-astra \
  --config model_reasoning_effort=medium \
  --sandbox read-only \
  --ephemeral \
  --cd "$REPO_DIR" \
  --output-last-message "$SCRATCH_DIR/evidence.md" \
  - < "$SCRATCH_DIR/reader-prompt.md" \
  > "$SCRATCH_DIR/reader.stdout" 2> "$SCRATCH_DIR/reader.stderr"
```

`gpt-6-astra` is the current id. Ids change, so confirm in the run output that this id answered before you trust the read.

Keep existing approval settings. Filesystem read-only mode does not restrict external MCP writes; limit this assignment to read operations under the host's tool permissions.

Run in the background so the parent can give progress updates. Allow one attempt of up to ten minutes. On timeout, stop the child and confirm it has stopped. Report failures rather than retrying unchanged conditions. A different Astra route is appropriate when it supplies a missing capability, such as image access. If no Astra route can read the ticket, the parent reads it with its own Linear tools as `SKILL.md` describes.

Check the exit status and read `evidence.md`. An empty response, startup banner, or access error is not a completed read, even with a successful exit status. Return partial findings with their limitations.

Check model and effort in execution metadata when available. Otherwise report only the requested settings; the model's self-description is not proof. If no available Astra route can inspect the images, tell the parent which remain unread. The parent opens them with its own tools and asks the user only for images it still cannot see.
