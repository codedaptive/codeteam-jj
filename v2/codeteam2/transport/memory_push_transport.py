"""MemoryPushTransport: the planned transport through memory's MCP push."""


class MemoryPushTransport:
    """Not built yet: waits on memory's MCP push support. Shape, for whoever builds it (codeteam v2
    or toolkit): enqueue the message as a MessageQueue item addressed to the session's agent, carrying the
    store's id, and let memory push it; mark it delivered when memory reports the push accepted."""
    name = "memory-push"

    def __init__(self, *_, **__):
        raise NotImplementedError("memory push: planned once memory's MCP server supports push")
