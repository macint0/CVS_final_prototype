# Presenting and deploying

Two copies of the app:

| | Where it runs | Models that answer | Use it for |
|---|---|---|---|
| **Live** | Your GPU machine | All: `qp:*`, `Frame geometry`, `stub` | The demo in the room |
| **Public backup** | Streamlit Community Cloud (free, CPU only) | `Frame geometry` on the bundled Demo examples | A link people can open, and a fallback if the GPU machine fails |

The public copy has no GPU and no private `QuantiPhy` folder. It answers the Demo examples from
detections saved in `demo/cache/`. New uploads there show a note instead of an answer, unless you
connect the GPU detector (section 4).

---

## 1. Live demo on the GPU machine

Follow [README.md](README.md) as before. The checkout no longer has to be named `prototype`:

```powershell
python -m streamlit run CVS_final_prototype/app.py
```

To keep `QuantiPhy` somewhere other than next to the checkout, set `QUANTIPHY_ROOT` to its path.

Checklist for the day:
- Start the app and run each model once before the talk, so the weights are already loaded.
- Keep the public backup link open in another tab.
- Have a short screen recording of the real models in case both fail.

## 2. Add the Demo examples (once, on the GPU machine)

1. Copy 3–5 short clips into `demo/clips/`. QuantiPhy validation videos work well because you
   know their ground truth. Check that the dataset's license allows you to republish them;
   otherwise use your own clips. Keep each clip small (a few MB): they are committed to git.
2. In `demo/examples.json`, add one entry per clip to `"examples"`, copying the fields of
   `"_template"`. `ground_truth`, `depth_info`, `fps` and `description` are optional.
3. In the GPU environment (`requirements-geometry-worker.txt`), run:

   ```powershell
   python CVS_final_prototype/build_demo_cache.py
   ```

   It detects the objects each prior and question name, saves the result in `demo/cache/`, and
   prints each answer next to its ground truth. Reword or replace any example it reports as
   **NO MEASUREMENT**, then run it again (saved detections are reused).
4. Check them in the app: **Input → Demo examples**. Then commit and push:

   ```powershell
   git add demo
   git commit -m "Add demo examples with saved detections"
   git push
   ```

Saved detections match the exact media and the objects named in the prior and question. If a
presenter edits the wording so it names other objects, Frame geometry needs the GPU detector again.

## 3. Deploy the public backup (Streamlit Community Cloud)

1. Go to <https://share.streamlit.io> and sign in with the GitHub account that owns the fork.
2. **Create app → Deploy a public app from GitHub**, then fill in:
   - Repository: `macint0/CVS_final_prototype`
   - Branch: `deploy`
   - Main file path: `app.py`
   - Advanced settings → Python version: **3.12**
3. Click **Deploy**. The first build takes a few minutes.

Every push to the `deploy` branch redeploys the app automatically.

## 4. Optional: let the public app measure new uploads

The public app can send uploads to your GPU machine's detector:

1. On the GPU machine, start the worker (see README → *GPU detector*) with a long random
   `FRAME_GEOMETRY_TOKEN`.
2. Expose it over HTTPS, for example with Cloudflare Tunnel:
   `cloudflared tunnel --url http://127.0.0.1:8000`.
3. In Streamlit Cloud → your app → **Settings → Secrets**, add:

   ```toml
   FRAME_GEOMETRY_URL = "https://<your-tunnel>.trycloudflare.com/detect"
   FRAME_GEOMETRY_TOKEN = "<the same token>"
   ```

This only works while the GPU machine and tunnel are running. Anyone with the app link can then
use your GPU for detection, so turn the tunnel off after the presentation.
