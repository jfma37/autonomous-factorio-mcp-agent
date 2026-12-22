"""Start FLE's MCP server over stdio, with the patches from fle_patches.py applied."""

import sys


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

from fle_patches import mcp  # noqa: E402

mcp.run()
