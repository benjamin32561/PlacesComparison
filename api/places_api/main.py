"""The read API for PlacesComparison: ``uvicorn places_api.main:app``.

Every response carries an ETag built from the data files' modification times and the API code itself; a request with
a matching ``If-None-Match`` gets 304. Computed views are cached per data version.
"""

from __future__ import annotations

import hashlib
import re
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse, Response

from .catalog import THEMES, catalog
from .cells import ESTIMATE_KINDS, at, is_cell
from .store import DOMAINS, Store
from .values import BASE, FLAT_M2, GROSS_USD, ZONES, Values, zone_of

PROJECT = Path(__file__).resolve().parents[2]
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{0,80}$")
# The code's own fingerprint: a new catalog or computation must not be answered with a 304 for the old one.
CODE = hashlib.sha256(b"".join(p.read_bytes() for p in sorted(Path(__file__).resolve().parent.rglob("*.py")))).hexdigest()[:8]
# The salary a view is computed at: whole dollars, default the project's scenario. Bounded so a request cannot ask for
# absurd values; each salary is its own cached view, and at most MEMO_MAX views are kept.
SALARY = Query(int(GROSS_USD), ge=1_000, le=10_000_000, description="Gross yearly salary in whole US dollars.")
MEMO_MAX = 48


def doc_index(root: Path = PROJECT) -> dict[str, Path]:
    """The documents the API may serve, by slug.

    Only these files are readable through ``/api/docs``: README, PRODUCT, DESIGN, ``docs/*.md`` and
    ``docs/methods/*.md``. A slug is the file stem in lower case (methods files are prefixed ``methods-``).

    Parameters
    ----------
    root:
        The project folder.

    Returns
    -------
    dict[str, Path]
        Slug to absolute file path.

    Raises
    ------
    This function does not raise.
    """
    files = [root / "README.md", root / "PRODUCT.md", root / "DESIGN.md"]
    files += sorted((root / "docs").glob("*.md")) + sorted((root / "docs" / "methods").glob("*.md"))
    out: dict[str, Path] = {}
    for f in files:
        if not f.is_file():
            continue
        slug = ("methods-" if f.parent.name == "methods" else "") + f.stem.lower().replace("_", "-").replace(".", "-")
        out[slug] = f.resolve()
    return out


def create_app(store: Store | None = None) -> FastAPI:
    """Build the FastAPI app over a store.

    Parameters
    ----------
    store:
        The data reader; a default ``Store`` over ``PlacesComparison/data`` when None.

    Returns
    -------
    FastAPI
        The app with every ``/api`` route.

    Raises
    ------
    This function does not raise.
    """
    st = store or Store()
    app = FastAPI(title="Places API")
    app.add_middleware(GZipMiddleware, minimum_size=2048)
    memo: dict[tuple[str, str], Any] = {}
    lock = threading.Lock()

    def values(salary: float = GROSS_USD) -> Values:
        """A ``Values`` over the current catalog at a gross salary.

        Parameters
        ----------
        salary:
            Gross yearly salary in dollars.

        Returns
        -------
        Values

        Raises
        ------
        FileNotFoundError, json.JSONDecodeError
            A data file is missing or being written.
        """
        return Values(st, catalog(st.basket()), salary)

    def cached(request: Request, name: str, build: Callable[[], Any]) -> Response:
        """Answer with ``build()`` for the current data version, or 304 when the client holds it.

        Parameters
        ----------
        request:
            The incoming request (for ``If-None-Match``).
        name:
            Cache key for this view.
        build:
            Produces the JSON payload.

        Returns
        -------
        Response
            200 with the payload and an ETag, or 304.

        Raises
        ------
        HTTPException
            503 when a data file cannot be read (for example while a script is writing it).
        """
        try:
            version = st.version()
        except FileNotFoundError as e:
            raise HTTPException(503, f"Data file missing: {e}") from e
        etag = f'W/"{version}-{CODE}-{name}"'
        if request.headers.get("if-none-match") == etag:
            return Response(status_code=304, headers={"ETag": etag})
        key = (name, version)
        with lock:
            hit = memo.get(key)
        if hit is None:
            try:
                hit = build()
            except ValueError as e:
                raise HTTPException(503, f"Data file unreadable, try again: {e}") from e
            with lock:
                for k in [k for k in memo if k[0] == name or k[1] != version]:
                    del memo[k]
                while len(memo) >= MEMO_MAX:
                    del memo[next(iter(memo))]
                memo[key] = hit
        return JSONResponse(hit, headers={"ETag": etag, "Cache-Control": "no-cache"})

    def place_rows() -> list[dict[str, Any]]:
        """Places with zone, children and coordinates.

        Returns
        -------
        list[dict]

        Raises
        ------
        As ``Store.places``.
        """
        places = st.places()
        geo = st.geo()
        flights = st.domain("flights")
        kids: dict[str, list[str]] = {}
        for p in places:
            if p.get("parent_id"):
                kids.setdefault(p["parent_id"], []).append(p["id"])
        out = []
        for p in places:
            g = geo["places"].get(p["id"], {})
            out.append({
                "id": p["id"], "name": p["name"], "kind": p["kind"], "role": p.get("role"), "country": p["country"],
                "region": p.get("region"), "zone": zone_of(p["country"]), "parent_id": p.get("parent_id"),
                "children": kids.get(p["id"], []), "basis": p.get("basis"),
                "lat": g.get("lat"), "lon": g.get("lon"), "town": g.get("label_town"),
                "airport": (at(flights.get(p["id"]), ["origin_airport"]) or {}).get("value"),
            })
        return out

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        """Liveness and data freshness.

        Returns
        -------
        dict
            ``ok``, ``version``, ``built`` (ISO time of the newest data file), ``places``.

        Raises
        ------
        HTTPException
            503 when the data cannot be read.
        """
        try:
            return {"ok": True, "version": st.version(), "places": len(st.places()),
                    "built": datetime.fromtimestamp(st.built(), timezone.utc).isoformat(timespec="minutes")}
        except (FileNotFoundError, ValueError) as e:
            raise HTTPException(503, str(e)) from e

    @app.get("/api/meta")
    def meta(request: Request) -> Response:
        """Catalog, themes, zones, FX, basket lines, estimate kinds (text and short label), docs list and topic headers.

        Returns
        -------
        Response
            JSON.

        Raises
        ------
        HTTPException
            503 on unreadable data.
        """
        def build() -> dict[str, Any]:
            fx = st.fx()
            return {
                "base": BASE, "gross_usd": GROSS_USD, "flat_m2": FLAT_M2, "themes": list(THEMES), "zones": list(ZONES),
                "measures": [m.public() for m in catalog(st.basket())], "skus": st.basket(),
                "fx": {"as_of": fx.get("as_of"), "rates": fx.get("rates"), "source": fx.get("source")},
                "airports": {k: {"lat": v.get("lat"), "lon": v.get("lon"), "name": v.get("name")} for k, v in st.geo()["airports"].items()},
                "estimate_kinds": ESTIMATE_KINDS, "built": datetime.fromtimestamp(st.built(), timezone.utc).isoformat(timespec="minutes"),
                "domains": {d: st.domain_meta(d) for d in DOMAINS},
                "docs": [{"slug": s, "title": _title(p), "file": str(p.relative_to(PROJECT)).replace("\\", "/")} for s, p in doc_index().items()],
            }
        return cached(request, "meta", build)

    @app.get("/api/places")
    def places(request: Request) -> Response:
        """Every place with zone, parent, children and coordinates.

        Returns
        -------
        Response
            JSON list.

        Raises
        ------
        HTTPException
            503 on unreadable data.
        """
        return cached(request, "places", place_rows)

    @app.get("/api/values")
    def all_values(request: Request, salary: int = SALARY) -> Response:
        """Every measure for every place at a gross salary: ``{place: {measure: {v, e, f, q, nv, d, g, l}}}``.

        Parameters
        ----------
        salary:
            Gross yearly salary in whole dollars.

        Returns
        -------
        Response
            JSON.

        Raises
        ------
        HTTPException
            503 on unreadable data.
        """
        return cached(request, f"values:{salary}", lambda: values(salary).matrix())

    @app.get("/api/money")
    def money(request: Request, salary: int = SALARY) -> Response:
        """A year at a gross salary per place: what the law and the class flat take, and what the basket costs.

        Parameters
        ----------
        salary:
            Gross yearly salary in whole dollars.

        Returns
        -------
        Response
            JSON.

        Raises
        ------
        HTTPException
            503 on unreadable data.
        """
        return cached(request, f"money:{salary}", lambda: values(salary).money())

    @app.get("/api/basket")
    def basket(request: Request) -> Response:
        """The 44 basket lines for every place.

        Returns
        -------
        Response
            JSON.

        Raises
        ------
        HTTPException
            503 on unreadable data.
        """
        return cached(request, "basket", lambda: values().basket())

    @app.get("/api/coverage")
    def coverage(request: Request) -> Response:
        """Filled, estimated and missing, by topic and measure, with reasons and publishers.

        Returns
        -------
        Response
            JSON.

        Raises
        ------
        HTTPException
            503 on unreadable data.
        """
        return cached(request, "coverage", lambda: values().coverage())

    @app.get("/api/places/{pid}")
    def place(pid: str, request: Request, salary: int = SALARY) -> Response:
        """Everything on one place: its row, every topic's cells with provenance, its money breakdown at a salary.

        Parameters
        ----------
        pid:
            Place id.
        salary:
            Gross yearly salary in whole dollars, for the money breakdown.

        Returns
        -------
        Response
            JSON ``{"place", "domains": {topic: row}, "money"}``.

        Raises
        ------
        HTTPException
            404 for an unknown place; 503 on unreadable data.
        """
        if not SLUG.match(pid) or pid not in {p["id"] for p in st.places()}:
            raise HTTPException(404, f"No place with the id {pid}")

        def build() -> dict[str, Any]:
            row = next(p for p in place_rows() if p["id"] == pid)
            return {"place": row, "domains": {d: st.domain(d).get(pid) or {} for d in DOMAINS}, "money": values(salary).money()[pid]}
        return cached(request, f"place:{pid}:{salary}", build)

    @app.get("/api/cell")
    def cell(domain: str = Query(...), place: str = Query(...), path: str = Query(...)) -> dict[str, Any]:
        """One cell with all its provenance fields.

        Parameters
        ----------
        domain:
            Topic name.
        place:
            Place id.
        path:
            Dotted path inside the row, such as ``city.homicide_per_100k``.

        Returns
        -------
        dict
            ``{"cell": {...}}``; ``cell`` is null when the field does not exist.

        Raises
        ------
        HTTPException
            404 for an unknown topic.
        """
        if domain not in DOMAINS:
            raise HTTPException(404, f"No topic {domain}")
        c = at(st.domain(domain).get(place), path.split("."))
        return {"cell": c if is_cell(c) else None}

    @app.get("/api/docs/{slug}")
    def doc(slug: str) -> dict[str, Any]:
        """One allow-listed markdown document.

        Parameters
        ----------
        slug:
            A slug from ``/api/meta`` ``docs``.

        Returns
        -------
        dict
            ``{"slug", "title", "file", "markdown"}``.

        Raises
        ------
        HTTPException
            404 for anything not in the allow-list.
        """
        idx = doc_index()
        if not SLUG.match(slug) or slug not in idx:
            raise HTTPException(404, "No such document")
        p = idx[slug]
        return {"slug": slug, "title": _title(p), "file": str(p.relative_to(PROJECT)).replace("\\", "/"), "markdown": p.read_text(encoding="utf-8")}

    return app


def _title(path: Path) -> str:
    """A document's first heading, or its file name.

    Parameters
    ----------
    path:
        Markdown file.

    Returns
    -------
    str

    Raises
    ------
    This function does not raise; an unreadable file gives its name.
    """
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    except OSError:
        pass
    return path.stem.replace("-", " ").replace("_", " ")


app = create_app()
