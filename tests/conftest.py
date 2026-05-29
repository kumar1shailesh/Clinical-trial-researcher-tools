from __future__ import annotations

import os

# Force test-safe env BEFORE any trials_ai import — pydantic-settings reads
# env at module load.
os.environ["DISABLE_AUTH"] = "true"
os.environ["ALLOW_LIVE_REGISTRIES"] = "false"   # never hit network in CI
os.environ["ALLOW_PHI"] = "false"
