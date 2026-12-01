# Deploy the portfolio and move the Practical Test to proof

## Review 2 Linux networking question-answering app

The public app route is `/rag`. The import record at `/rag/import` reads the stored passages and embedding status from SQLite. Startup imports the bundled Ubuntu Server and sudo-rs passages. The first live question creates the document vectors. Later questions reuse them.

For local development, put `OPENAI_API_KEY` in the ignored `.env` beside `studio.py` and run `python studio.py run --port 8012`. Open `http://127.0.0.1:8012/rag`. In another terminal, run `python scripts/check_review2.py http://127.0.0.1:8012` to make one real model request and print its checked trace.

For the existing deployment, add the key privately to `/opt/app-studio/app.env` on the Droplet. Compose reads this file when it creates the app container. Keep the existing settings in it. After the normal release, run `python scripts/check_review2.py https://edgarstevenojeda.site` to check the public endpoint. The optional `--save FILE` writes a receipt. Use a different filename for each environment.

Without a key the app shows keyword matches and explicitly labels generation as pending. With a key the public demo allows 12 model-enabled requests per UTC day across all visitors. The limit and stored vectors live on the existing persistent volume.

The FastAPI portfolio serves `edgarstevenojeda.site`. The existing Practical Test production container serves `proof.edgarstevenojeda.site`. QA keeps its existing hostname. The commands below assume the server layout from the Practical Test repository. Use a root shell on the Droplet for server commands.

## Prepare the Droplet

1. Point the `proof` DNS record at the same Droplet as the apex (an existing wildcard may cover it). Check both names with `dig +short`. Confirm `docker network inspect hosting-web` succeeds.
2. Copy this directory's `compose.yaml`, `app-studio-deploy`, and `proof-preview.yaml` to a staging directory on the Droplet. From that directory run:

   ```bash
   install -d -m 755 /opt/app-studio
   install -m 644 compose.yaml proof-preview.yaml /opt/app-studio/
   install -m 755 app-studio-deploy /usr/local/sbin/app-studio-deploy
   (umask 077; set -C; printf 'APP_SECRET=%s\n' "$(openssl rand -hex 48)" > /opt/app-studio/app.env)
   ```

   Create the secret once. Keep the existing file on subsequent installs. The named volume `app-studio_accounts` holds SQLite data across deployments. Back it up before removing volumes.
3. Run `visudo -f /etc/sudoers.d/app-studio` and add this line for the existing deploy user:

   ```text
   edgarsteven ALL=(root) NOPASSWD: /usr/local/sbin/app-studio-deploy
   ```

   Keep the installed script, Compose configuration, and their parent directories owned by root and writable only by root. The helper accepts only this repository's image with a full commit SHA. For a private GHCR package, configure read access for the Droplet's root Docker client.

## Verify the old content at both hostnames

Avoid deploying the Practical Test during the move. In the same root shell, capture the current homepage and reuse its running image:

```bash
set -euo pipefail
old_container=$(docker ps -q --filter label=com.docker.compose.project=is373-prod --filter label=com.docker.compose.service=site)
export IMAGE=$(docker inspect --format '{{.Config.Image}}' "$old_container")
export STAGE=prod SITE_HOST=edgarstevenojeda.site
curl -fsS "https://$SITE_HOST/" -o /opt/app-studio/pre-cutover.html
docker compose -p is373-prod -f /opt/is373-practical/compose.yaml -f /opt/app-studio/proof-preview.yaml up -d --pull never
curl -fsS --retry 6 --retry-all-errors https://proof.edgarstevenojeda.site/ -o /tmp/app-studio-proof.html
cmp /opt/app-studio/pre-cutover.html /tmp/app-studio-proof.html
```

A silent, successful `cmp` confirms the proof homepage matches the original bytes. Open proof in a browser and check its assets before enabling the new app.

## Release FastAPI

In this app's GitHub repository, configure Actions secrets `DEPLOY_HOST`, `DEPLOY_USER`, `DEPLOY_SSH_KEY`, and `DEPLOY_KNOWN_HOSTS` using the trusted host key and a key authorized for the deploy user. Set the Actions repository **variable** `APP_STUDIO_DEPLOY` to `true` when ready to switch the apex.

Push the deployment files to main through your normal review process, or run **Actions → Check → Run workflow** on main if they are already merged. Both existing test jobs must pass. The deploy job builds the image, starts it with production settings on the runner, publishes the tested image to GHCR, then invokes the installed helper on the Droplet. The app's higher router priority takes over the apex when Traefik discovers the healthy container. Proof continues serving Apache.

Check `https://edgarstevenojeda.site/health` for `{"status":"ok","mode":"production"}`. Open the homepage, create a throwaway account, sign in, and try logout. Confirm proof still shows the Practical Test.

## Finish the move and preserve future Practical Test deployments

In the **Practical Test repository**, change only the production assignment in `scripts/deploy.sh` to `SITE_HOST="proof.edgarstevenojeda.site"`. Apply the same edit to the root-owned installed copy, `/usr/local/sbin/is373-deploy`. Update the Practical Test README's production link. Its existing workflow can continue deploying to its original Compose project.

In the root shell from the preview step, run the updated helper with the **old Practical Test image** captured in `IMAGE`:

```bash
/usr/local/sbin/is373-deploy prod "$IMAGE"
curl -fsS https://proof.edgarstevenojeda.site/ -o /tmp/app-studio-proof.html
cmp /opt/app-studio/pre-cutover.html /tmp/app-studio-proof.html
curl -fsS https://edgarstevenojeda.site/health
```

The helper reapplies the base Practical Test Compose file, removing the temporary dual-host rule. If the original shell closed, recover the image reference from the running `is373-prod` container using the same inspection commands above.

## Roll back the cutover

Disable the app's deployment variable and wait for any in-flight deployment to finish. Reapply the Practical Test dual-host override using the preview commands above, **skipping the original homepage capture**. Stop only the FastAPI container with `docker stop "$(docker ps -q --filter label=com.docker.compose.project=app-studio --filter label=com.docker.compose.service=app)"`. Check both domains against the saved homepage. Keep the database volume. For a lasting rollback, restore the Practical Test helper's production hostname in its repository and installed copy before resuming Practical Test releases.
