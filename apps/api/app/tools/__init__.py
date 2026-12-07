from langchain_core.tools import BaseTool


def get_domain_tools(org_id: str) -> list[BaseTool]:
    """Return tenant-scoped domain tools for the active organization.

    Client projects add custom read/write tools here and bind them to the
    selected org_id so every tool call remains tenant-isolated.
    """
    _ = org_id
    return []
