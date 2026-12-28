"""Expose the same Python checks to LangChain."""
from langchain_core.tools import tool
import pc_checks

check_storage = tool(pc_checks.check_storage)
check_system_health = tool(pc_checks.check_system_health)


if __name__ == "__main__":
    print(check_storage.invoke({}))
    print(check_system_health.invoke({}))
