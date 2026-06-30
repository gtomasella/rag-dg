__version__ = "0.1.0"

# ChromaDB 0.5.x calls posthog.capture() with a 3-positional-arg signature that
# posthog>=4 dropped, spamming "Failed to send telemetry event ... capture()
# takes 1 positional argument but 3 were given" to stderr. Neutralize the broken
# telemetry call once, at import time, before any Chroma client is created.
import os as _os
_os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")
try:
    import posthog as _posthog
    _posthog.disabled = True
    _posthog.capture = lambda *a, **k: None
except Exception:
    pass
