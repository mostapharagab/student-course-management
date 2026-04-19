from collections import defaultdict, deque

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException
from app.models.course import Course
from app.models.course_allowed_department import CourseAllowedDepartment
from app.models.course_prerequisite import CoursePrerequisite
from app.models.department import Department


async def build_course_graph(db: AsyncSession, dept_id: int) -> dict:
    dept_result = await db.execute(select(Department).where(Department.id == dept_id))
    dept = dept_result.scalar_one_or_none()
    if not dept:
        raise NotFoundException(f"Department with id {dept_id} not found")

    courses_result = await db.execute(
        select(Course)
        .join(CourseAllowedDepartment, CourseAllowedDepartment.course_id == Course.id)
        .where(
            CourseAllowedDepartment.department_id == dept_id,
            Course.is_active.is_(True),
        )
        .order_by(Course.code)
    )
    courses = courses_result.scalars().all()

    course_ids = {c.id for c in courses}
    course_by_id = {c.id: c for c in courses}

    edges: list[tuple[int, int]] = []
    if course_ids:
        rows = await db.execute(
            select(CoursePrerequisite).where(
                CoursePrerequisite.course_id.in_(course_ids),
                CoursePrerequisite.prerequisite_id.in_(course_ids),
            )
        )
        edges = [(r.course_id, r.prerequisite_id) for r in rows.scalars().all()]

    topo_order, children = _kahn_toposort(course_ids, edges, course_by_id)
    layer = _compute_layers(topo_order, children)
    parents = _build_parents(course_ids, edges)

    level_buckets: dict[int, list] = defaultdict(list)
    for cid in topo_order:
        level_buckets[layer[cid]].append(course_by_id[cid])
    topological_order = [
        {"level": lvl, "courses": level_buckets[lvl]}
        for lvl in sorted(level_buckets)
    ]

    graph_string = _render(dept, course_by_id, edges, layer, parents, topological_order)

    return {
        "department_id": dept.id,
        "department_name": dept.name,
        "department_code": dept.code,
        "graph_string": graph_string,
        "topological_order": topological_order,
    }


def _build_parents(
    course_ids: set[int],
    edges: list[tuple[int, int]],
) -> dict[int, list[int]]:
    parents: dict[int, list[int]] = {cid: [] for cid in course_ids}
    for course_id, prereq_id in edges:
        parents[course_id].append(prereq_id)
    return parents


def _kahn_toposort(
    course_ids: set[int],
    edges: list[tuple[int, int]],
    course_by_id: dict,
) -> tuple[list[int], dict[int, list[int]]]:
    """
    Kahn's BFS toposort. Returns (order, children) so callers can reuse the
    adjacency list without rebuilding it.
    Ties broken alphabetically by course code for deterministic output.
    """
    by_code = lambda cid: course_by_id[cid].code

    children: dict[int, list[int]] = {cid: [] for cid in course_ids}
    in_degree: dict[int, int] = {cid: 0 for cid in course_ids}

    for course_id, prereq_id in edges:
        children[prereq_id].append(course_id)
        in_degree[course_id] += 1

    # Pre-sort each child list once so the inner loop never re-sorts
    for cid in children:
        children[cid].sort(key=by_code)

    queue: deque[int] = deque(sorted([c for c in course_ids if in_degree[c] == 0], key=by_code))
    order: list[int] = []

    while queue:
        node = queue.popleft()
        order.append(node)
        for child in children[node]:
            in_degree[child] -= 1
            if in_degree[child] == 0:
                queue.append(child)

    return order, children


def _compute_layers(
    topo_order: list[int],
    children: dict[int, list[int]],
) -> dict[int, int]:
    """Longest-path layering using the already-built children adjacency list."""
    layer: dict[int, int] = {cid: 0 for cid in topo_order}
    for cid in topo_order:
        for child in children[cid]:
            layer[child] = max(layer[child], layer[cid] + 1)
    return layer


def _render(
    dept,
    course_by_id: dict,
    edges: list[tuple[int, int]],
    layer: dict[int, int],
    parents: dict[int, list[int]],
    topological_order: list[dict],
) -> str:
    title = f"Course Dependency Graph: {dept.name} ({dept.code})"
    bar = "━" * len(title)
    lines: list[str] = [bar, title, bar, ""]

    if not course_by_id:
        lines.append("  (no active courses found for this department)")
        return "\n".join(lines)

    max_layer = max(layer.values())
    for lvl in range(max_layer + 1):
        layer_ids = sorted(
            [cid for cid, l in layer.items() if l == lvl],
            key=lambda x: course_by_id[x].code,
        )
        header = (
            "Layer 0  (no prerequisites in this department):"
            if lvl == 0
            else f"Layer {lvl}:"
        )
        lines.append(header)
        for cid in layer_ids:
            c = course_by_id[cid]
            prereq_codes = ", ".join(
                course_by_id[pid].code
                for pid in sorted(parents[cid], key=lambda x: course_by_id[x].code)
            )
            suffix = f"  ◄  {prereq_codes}" if prereq_codes else ""
            lines.append(f"  • {c.code:<12} {c.name:<38} {c.credits} cr{suffix}")
        lines.append("")

    if edges:
        lines.append("Edges  (A ──► B  means  A must be completed before B):")
        sorted_edges = sorted(
            edges, key=lambda e: (course_by_id[e[1]].code, course_by_id[e[0]].code)
        )
        for course_id, prereq_id in sorted_edges:
            lines.append(f"  {course_by_id[prereq_id].code:<12} ──►  {course_by_id[course_id].code}")
        lines.append("")
    else:
        lines.append("  (no prerequisite relationships — all courses are independent)")
        lines.append("")

    lines.append("Topological order  (courses at the same level can be taken concurrently):")
    for entry in topological_order:
        codes = ", ".join(c.code for c in entry["courses"])
        lines.append(f"  Level {entry['level']}: {codes}")
    lines.append("")

    return "\n".join(lines)
