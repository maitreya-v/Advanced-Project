# Deploy Dashboard 2.0 to the existing Space

Target: https://huggingface.co/spaces/MaitreyaV/adhd-causal-network

The Space is a separate repository. Updating GitHub alone does not update it.
The workflow at `.github/workflows/deploy-huggingface.yml` stages the current
dashboard, uploads it to the existing Space, and removes the obsolete Space
files. It runs on pushes to `codex/all-project-work` and can be run manually
from that branch in GitHub Actions.

1. Create a fine-grained Hugging Face token with **write** access to
   `MaitreyaV/adhd-causal-network` at https://huggingface.co/settings/tokens.
2. In `maitreya-v/Advanced-Project` on GitHub, open **Settings → Secrets and
   variables → Actions → New repository secret**. Name it `HF_TOKEN` and paste
   the token there. Do not put it in a source file or Git remote URL.
3. Push the local `codex/all-project-work` branch to GitHub. This publishes the
   workflow and triggers **Deploy dashboard to Hugging Face**. The workflow
   builds a curated Space directory (~377 MiB with the 2026 validation
   references) before mirroring it to the Hub.

   ```sh
   git switch codex/all-project-work
   git push -u origin codex/all-project-work
   ```

4. Watch the GitHub Actions run, then the Space's **Build logs** and **App logs**.
   Confirm the Space's **Files** tab shows `Dashboard.py`, `Dashboard_2_0.py`,
   `storytelling/`, `dashboard_v2_viewport/`, `Dockerfile`, and the new
   `README.md`, and no longer shows the old
   `streamlit_year_age_graph_explorer.py` entrypoint.

The Docker Space starts `Dashboard_2_0.py` on port 7860. Its chain workspace is
currently a placeholder. The combined dashboard with Path story remains in the
repository but is not the Space's default app. Data saved inside the Space
container does not survive a rebuild or restart. The old Space commits remain
in its repository history if a rollback is needed.

For a local packaging check (no network or credentials):

```sh
python3 deploy/huggingface/build_space.py
```

The output is `.hf-space-dist/`, which is ignored by Git. It contains only
tracked app files and local research references needed by the dashboard.
