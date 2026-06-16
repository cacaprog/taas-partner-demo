"""TaskContentMap Protocol and global registry.

Each content map implements TaskContentMap: it declares which task and ICPs it
handles, and exposes a `build` method that reads pipeline artifacts and returns
a fully-populated ReportContext ready for template rendering.

Usage::

    from shared.generators.builders.content_maps import REGISTRY, TaskContentMap
    from shared.generators.report_models import ReportContext

    map_instance = REGISTRY["AQUIS-001"]()
    ctx: ReportContext = map_instance.build("dp-saas-001")
"""

from __future__ import annotations

from typing import ClassVar, Protocol, runtime_checkable

from shared.generators.report_models import ReportContext


@runtime_checkable
class TaskContentMap(Protocol):
    """Protocol that every per-task content map must satisfy.

    Attributes:
        task_id: Catalog task identifier, e.g. ``"AQUIS-001"``.
        supported_icps: List of ICP keys this map handles.
            Use ``["b2b_saas"]`` for B2B-SaaS-only tasks and
            ``["b2b_saas", "ecommerce"]`` for universal tasks.
    """

    task_id: ClassVar[str]
    supported_icps: ClassVar[list[str]]

    def build(self, case_id: str) -> ReportContext:
        """Read pipeline artifacts for *case_id* and return a ReportContext.

        Args:
            case_id: Folder-level case identifier, e.g. ``"dp-saas-001"``.

        Returns:
            A fully populated :class:`~shared.generators.report_models.ReportContext`
            ready to be passed to the report template engine.
        """
        ...


# Registry mapping task_id → TaskContentMap instance.
# Populated at module load time by each aquis*_map / reten*_map / diag*_map
# module registering itself, e.g.:
#
#   from shared.generators.builders.content_maps import REGISTRY
#   REGISTRY["AQUIS-001"] = Aquis001Map()
#
REGISTRY: dict[str, TaskContentMap] = {}


def get_registered_tasks() -> list[str]:
    """Return sorted list of task IDs with registered content maps.

    Useful for Gate 4 validation and other operations that need to verify
    which catalog tasks are available.

    Returns:
        Sorted list of registered task IDs, e.g. ["AQUIS-001", "DIAG-001", ...].
    """
    return sorted(REGISTRY.keys())
