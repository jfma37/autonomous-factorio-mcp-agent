"""Start FLE's MCP server over stdio, with the patches from fle_patches.py applied."""

import sys
import warnings


class ProtocolStdout:
    """Keep print() out of stdout, which carries the JSON-RPC messages.

    FLE prints status lines at any time, and a line that lands in the middle of the
    stream swallows the reply Claude Code is waiting for. The MCP transport writes to
    `sys.stdout.buffer`, so that stays the real stdout. Everything else goes to stderr.
    """

    def __init__(self, stdout):
        self.buffer = stdout.buffer

    def __getattr__(self, name):
        return getattr(sys.stderr, name)


sys.stdout = ProtocolStdout(sys.stdout)

# Hide the deprecation warnings of FLE's libraries. filterwarnings("ignore") is not enough,
# because fastmcp and authlib turn theirs back on when they are imported.
warnings.showwarning = lambda *args, **kwargs: None

from fle_patches import mcp  # noqa: E402

mcp.run()
