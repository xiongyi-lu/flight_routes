import csv
from collections import Counter
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

import cartopy.crs as ccrs
import cartopy.io.shapereader as shapereader
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.gridspec import GridSpec
from matplotlib.ticker import MaxNLocator


AIRPORTS_FILE = "airports.dat"
ROUTES_FILE = "routes.dat"
BASEMAP_DIR = "10m_physical"
DEFAULT_OUTPUT_FILE = "flight_routes.png"


def normalize_country_name(country):
    if country == "United Kingdom":
        return "England"
    return country


def load_airports(airports_path: Path):
    airports = {}
    skipped = 0

    with airports_path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        for row in reader:
            if len(row) < 8:
                skipped += 1
                continue

            airport_id = row[0].strip()
            latitude = row[6].strip()
            longitude = row[7].strip()
            airport_type = row[12].strip() if len(row) > 12 else ""

            if (
                not airport_id
                or airport_id == r"\N"
                or latitude == r"\N"
                or longitude == r"\N"
            ):
                skipped += 1
                continue

            if airport_type and airport_type != "airport":
                skipped += 1
                continue

            try:
                airports[airport_id] = {
                    "id": airport_id,
                    "name": row[1].strip() if len(row) > 1 else airport_id,
                    "city": row[2].strip() if len(row) > 2 else "",
                    "country": row[3].strip() if len(row) > 3 else "Unknown",
                    "iata": row[4].strip() if len(row) > 4 else "",
                    "latitude": float(latitude),
                    "longitude": float(longitude),
                }
            except ValueError:
                skipped += 1

    return airports, skipped


def load_routes(routes_path: Path, airports):
    valid_routes = []
    airport_ids_in_routes = set()
    skipped_missing_id = 0
    skipped_missing_airport = 0
    skipped_invalid_row = 0

    with routes_path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        for row in reader:
            if len(row) < 6:
                skipped_invalid_row += 1
                continue

            source_airport_id = row[3].strip()
            destination_airport_id = row[5].strip()

            if (
                not source_airport_id
                or not destination_airport_id
                or source_airport_id == r"\N"
                or destination_airport_id == r"\N"
            ):
                skipped_missing_id += 1
                continue

            source_airport = airports.get(source_airport_id)
            destination_airport = airports.get(destination_airport_id)

            if source_airport is None or destination_airport is None:
                skipped_missing_airport += 1
                continue

            valid_routes.append((source_airport, destination_airport))
            airport_ids_in_routes.add(source_airport_id)
            airport_ids_in_routes.add(destination_airport_id)

    return valid_routes, airport_ids_in_routes, {
        "skipped_missing_id": skipped_missing_id,
        "skipped_missing_airport": skipped_missing_airport,
        "skipped_invalid_row": skipped_invalid_row,
    }


def get_basemap_layers(basemap_dir: Path):
    return {
        "ocean": basemap_dir / "ne_10m_ocean.shp",
        "land": basemap_dir / "ne_10m_land.shp",
        "coastline": basemap_dir / "ne_10m_coastline.shp",
    }


def build_map_style():
    return {
        "figure_facecolor": "#dceffd",
        "title": {
            "label": "Global Flight Route Map",
            "fontsize": 22,
            "fontweight": "bold",
            "color": "#102a43",
            "pad": 18,
        },
        "background_layers": {
            "ocean": {"facecolor": "#b9e3ff", "edgecolor": "none", "zorder": 0},
            "land": {"facecolor": "#f5f1e6", "edgecolor": "none", "zorder": 1},
            "coastline": {
                "facecolor": "none",
                "edgecolor": "#7a8c74",
                "linewidth": 0.35,
                "zorder": 2,
            },
        },
        "route": {
            "color": "#0b3c5d",
            "linewidth": 0.18,
            "alpha": 0.08,
            "zorder": 4,
        },
        "airport": {
            "color": "#ff6b35",
            "size": 4,
            "alpha": 0.55,
            "zorder": 5,
        },
    }


def get_render_variants():
    return {
        "A": {
            "title": "A | Poster Dashboard",
            "subtitle": "A course-project poster with a hero map and side analysis panels.",
            "theme": {
                "figure_facecolor": "#07111f",
                "panel_facecolor": "#0d1b2a",
                "panel_edgecolor": "#294861",
                "text_primary": "#f8fbff",
                "text_secondary": "#9cb7d1",
                "route_color": "#64c7ff",
                "route_alpha": 0.05,
                "route_width": 0.2,
                "airport_color": "#ffd166",
                "airport_alpha": 0.7,
                "airport_size": 6,
                "hub_color": "#ff6b6b",
                "ocean_color": "#0b2545",
                "land_color": "#15314b",
                "coast_color": "#5fa8d3",
                "grid_color": "#274c77",
            },
        },
        "AB": {
            "title": "AB | Neon Poster Dashboard",
            "subtitle": "A poster-style dashboard with the neon palette, glow, and contrast of the sci-fi version.",
            "theme": {
                "figure_facecolor": "#02030a",
                "panel_facecolor": "#081221",
                "panel_edgecolor": "#2de2e6",
                "text_primary": "#effbff",
                "text_secondary": "#94f1ff",
                "route_color": "#2de2e6",
                "route_alpha": 0.045,
                "route_width": 0.22,
                "airport_color": "#ff2a6d",
                "airport_alpha": 0.75,
                "airport_size": 7,
                "hub_color": "#ffe66d",
                "ocean_color": "#03111f",
                "land_color": "#071b2b",
                "coast_color": "#1b9aaa",
                "grid_color": "#12324f",
            },
        },
        "B": {
            "title": "B | Neon Network",
            "subtitle": "A high-contrast sci-fi interpretation that pushes atmosphere and glow.",
            "theme": {
                "figure_facecolor": "#02030a",
                "panel_facecolor": "#081221",
                "panel_edgecolor": "#2de2e6",
                "text_primary": "#effbff",
                "text_secondary": "#94f1ff",
                "route_color": "#2de2e6",
                "route_alpha": 0.045,
                "route_width": 0.22,
                "airport_color": "#ff2a6d",
                "airport_alpha": 0.75,
                "airport_size": 7,
                "hub_color": "#ffe66d",
                "ocean_color": "#03111f",
                "land_color": "#071b2b",
                "coast_color": "#1b9aaa",
                "grid_color": "#12324f",
            },
        },
        "C": {
            "title": "C | Analytical Atlas",
            "subtitle": "A polished academic layout with more restrained color and cleaner chart reading.",
            "theme": {
                "figure_facecolor": "#f4f3ee",
                "panel_facecolor": "#ffffff",
                "panel_edgecolor": "#d8d5cc",
                "text_primary": "#1f2933",
                "text_secondary": "#52606d",
                "route_color": "#486581",
                "route_alpha": 0.05,
                "route_width": 0.18,
                "airport_color": "#d97b29",
                "airport_alpha": 0.55,
                "airport_size": 5,
                "hub_color": "#c05621",
                "ocean_color": "#d9ecf7",
                "land_color": "#f6f1e7",
                "coast_color": "#7b8794",
                "grid_color": "#d9e2ec",
            },
        },
    }


def build_output_paths(base_dir: Path):
    return {
        "default": base_dir / DEFAULT_OUTPUT_FILE,
        "A": base_dir / "flight_routes_variant_a.png",
        "AB": base_dir / "flight_routes_variant_ab.png",
        "B": base_dir / "flight_routes_variant_b.png",
        "C": base_dir / "flight_routes_variant_c.png",
        "pdf": base_dir / "flight_routes_showcase.pdf",
    }


def great_circle_distance_km(source_airport, destination_airport):
    lat1 = radians(source_airport["latitude"])
    lon1 = radians(source_airport["longitude"])
    lat2 = radians(destination_airport["latitude"])
    lon2 = radians(destination_airport["longitude"])
    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    haversine = (
        sin(delta_lat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(delta_lon / 2) ** 2
    )
    return 6371.0 * 2 * asin(sqrt(haversine))


def summarize_network(route_pairs, used_airport_ids, airports):
    hub_counter = Counter()
    route_lengths_km = []
    route_country_counter = Counter()

    for source_airport, destination_airport in route_pairs:
        source_id = source_airport.get("id") or source_airport.get("name")
        destination_id = destination_airport.get("id") or destination_airport.get("name")
        hub_counter[source_id] += 1
        hub_counter[destination_id] += 1
        route_country_counter[normalize_country_name(source_airport.get("country", "Unknown"))] += 1
        route_country_counter[normalize_country_name(destination_airport.get("country", "Unknown"))] += 1
        route_lengths_km.append(great_circle_distance_km(source_airport, destination_airport))

    used_airports = [airports[airport_id] for airport_id in used_airport_ids]
    country_counter = Counter(
        normalize_country_name(airport["country"]) for airport in used_airports
    )

    top_hubs = []
    for airport_id, route_count in hub_counter.most_common(10):
        airport = airports.get(airport_id)
        if airport is None:
            airport = next(
                airport_candidate
                for airport_candidate in used_airports
                if airport_candidate.get("name") == airport_id
            )
        label = airport.get("iata") or airport["name"]
        top_hubs.append(
            {
                "id": airport_id,
                "label": label,
                "name": airport["name"],
                "country": airport["country"],
                "count": route_count,
                "latitude": airport["latitude"],
                "longitude": airport["longitude"],
            }
        )

    airport_countries = [
        {"label": country, "count": count}
        for country, count in country_counter.most_common(8)
    ]
    route_countries = [
        {"label": country, "count": count}
        for country, count in route_country_counter.most_common(8)
    ]

    if route_lengths_km:
        average_length = sum(route_lengths_km) / len(route_lengths_km)
        longest_route = max(route_lengths_km)
    else:
        average_length = 0.0
        longest_route = 0.0

    kpi_cards = [
        ("Airports", f"{len(used_airport_ids):,}"),
        ("Routes", f"{len(route_pairs):,}"),
        ("Avg Length", f"{average_length:,.0f} km"),
        ("Longest", f"{longest_route:,.0f} km"),
    ]

    return {
        "top_hubs": top_hubs,
        "route_lengths_km": route_lengths_km,
        "airport_countries": airport_countries,
        "route_countries": route_countries,
        "kpi_cards": kpi_cards,
    }


def add_shapefile_layer(ax, shapefile_path: Path, style):
    reader = shapereader.Reader(str(shapefile_path))
    ax.add_geometries(
        reader.geometries(),
        ccrs.PlateCarree(),
        facecolor=style.get("facecolor", "none"),
        edgecolor=style.get("edgecolor", "none"),
        linewidth=style.get("linewidth", 0),
        zorder=style.get("zorder", 0),
    )


def style_panel(ax, theme):
    ax.set_facecolor(theme["panel_facecolor"])
    for spine in ax.spines.values():
        spine.set_color(theme["panel_edgecolor"])
        spine.set_linewidth(1.2)
    ax.tick_params(colors=theme["text_primary"], labelsize=10, width=1.0)
    ax.title.set_color(theme["text_primary"])
    ax.grid(True, axis="x", color=theme["grid_color"], alpha=0.35, linewidth=0.8)
    ax.xaxis.set_major_locator(MaxNLocator(5))
    ax.yaxis.set_major_locator(MaxNLocator(6))
    ax.xaxis.label.set_color(theme["text_primary"])
    ax.yaxis.label.set_color(theme["text_primary"])


def prepare_ranked_barh_data(items, limit):
    subset = items[:limit]
    labels = [item["label"] for item in subset][::-1]
    counts = [item["count"] for item in subset][::-1]
    positions = list(range(len(labels)))
    return labels, counts, positions


def add_map_axes(fig, spec, projection, theme):
    ax = fig.add_subplot(spec, projection=projection)
    ax.set_global()
    ax.set_facecolor(theme["ocean_color"])
    if hasattr(ax, "outline_patch"):
        ax.outline_patch.set_visible(False)
    for spine in ax.spines.values():
        spine.set_visible(False)
    return ax


def draw_map(ax, route_pairs, used_airports, basemap_layers, theme, top_hubs):
    layer_styles = {
        "ocean": {"facecolor": theme["ocean_color"], "edgecolor": "none", "zorder": 0},
        "land": {"facecolor": theme["land_color"], "edgecolor": "none", "zorder": 1},
        "coastline": {
            "facecolor": "none",
            "edgecolor": theme["coast_color"],
            "linewidth": 0.38,
            "zorder": 2,
        },
    }

    for layer_name in ("ocean", "land", "coastline"):
        add_shapefile_layer(ax, basemap_layers[layer_name], layer_styles[layer_name])

    for source_airport, destination_airport in route_pairs:
        ax.plot(
            [source_airport["longitude"], destination_airport["longitude"]],
            [source_airport["latitude"], destination_airport["latitude"]],
            transform=ccrs.Geodetic(),
            color=theme["route_color"],
            linewidth=theme["route_width"],
            alpha=theme["route_alpha"],
            zorder=3,
        )

    ax.scatter(
        [airport["longitude"] for airport in used_airports],
        [airport["latitude"] for airport in used_airports],
        transform=ccrs.PlateCarree(),
        s=theme["airport_size"],
        color=theme["airport_color"],
        alpha=theme["airport_alpha"],
        edgecolors="none",
        zorder=4,
    )

    if top_hubs:
        ax.scatter(
            [airport["longitude"] for airport in top_hubs],
            [airport["latitude"] for airport in top_hubs],
            transform=ccrs.PlateCarree(),
            s=max(theme["airport_size"] * 14, 40),
            color=theme["hub_color"],
            alpha=0.85,
            edgecolors="white" if theme["figure_facecolor"].startswith("#0") else "none",
            linewidths=0.35,
            zorder=5,
        )


def draw_kpi_panel(ax, summary, theme):
    ax.axis("off")
    ax.set_facecolor(theme["panel_facecolor"])
    ax.text(
        0.05,
        0.93,
        "Network Summary",
        color=theme["text_primary"],
        fontsize=15,
        fontweight="bold",
        transform=ax.transAxes,
    )
    positions = [(0.06, 0.58), (0.52, 0.58), (0.06, 0.18), (0.52, 0.18)]
    for (label, value), (x0, y0) in zip(summary["kpi_cards"], positions):
        card = plt.Rectangle(
            (x0, y0),
            0.38,
            0.22,
            facecolor=theme["figure_facecolor"],
            edgecolor=theme["panel_edgecolor"],
            linewidth=1.2,
            transform=ax.transAxes,
        )
        ax.add_patch(card)
        ax.text(
            x0 + 0.03,
            y0 + 0.13,
            value,
            color=theme["text_primary"],
            fontsize=16,
            fontweight="bold",
            transform=ax.transAxes,
        )
        ax.text(
            x0 + 0.03,
            y0 + 0.05,
            label,
            color=theme["text_secondary"],
            fontsize=10,
            transform=ax.transAxes,
        )
    legend_box = plt.Rectangle(
        (0.06, 0.02),
        0.84,
        0.1,
        facecolor=theme["figure_facecolor"],
        edgecolor=theme["panel_edgecolor"],
        linewidth=1.2,
        transform=ax.transAxes,
    )
    ax.add_patch(legend_box)
    ax.scatter(
        [0.12],
        [0.07],
        s=95,
        color=theme["hub_color"],
        edgecolors="white" if theme["figure_facecolor"].startswith("#0") else "none",
        linewidths=0.4,
        transform=ax.transAxes,
        zorder=3,
    )
    ax.text(
        0.19,
        0.055,
        "Yellow map dots = highest-connectivity hub airports",
        color=theme["text_secondary"],
        fontsize=10,
        transform=ax.transAxes,
    )


def draw_top_hubs_panel(ax, summary, theme):
    style_panel(ax, theme)
    hubs = summary["top_hubs"][:8]
    labels, counts, positions = prepare_ranked_barh_data(hubs, 8)
    ax.barh(positions, counts, color=theme["hub_color"], alpha=0.9)
    ax.set_yticks(positions, labels=labels)
    ax.set_title("Top Hub Airports", loc="left", fontsize=11, fontweight="bold", pad=8)
    ax.set_xlabel("Connected routes", color=theme["text_secondary"])
    ax.tick_params(axis="y", colors=theme["text_primary"], labelsize=10)
    ax.tick_params(axis="x", colors=theme["text_primary"], labelsize=9)


def draw_country_panel(ax, summary, theme):
    style_panel(ax, theme)
    countries = summary["airport_countries"][:6]
    labels = [item["label"] for item in countries]
    counts = [item["count"] for item in countries]
    ax.bar(labels, counts, color=theme["route_color"], alpha=0.85)
    ax.set_title("Airports by Country", loc="left", fontsize=11, fontweight="bold", pad=8)
    ax.set_ylabel("Airports", color=theme["text_secondary"])
    ax.tick_params(axis="x", rotation=18, labelsize=9, colors=theme["text_primary"])
    ax.tick_params(axis="y", colors=theme["text_primary"], labelsize=9)


def draw_route_country_panel(ax, summary, theme):
    style_panel(ax, theme)
    countries = summary["route_countries"][:6]
    labels, counts, positions = prepare_ranked_barh_data(countries, 6)
    ax.barh(positions, counts, color=theme["airport_color"], alpha=0.85)
    ax.set_yticks(positions, labels=labels)
    ax.set_title("Route Endpoints by Country", loc="left", fontsize=11, fontweight="bold", pad=8)
    ax.set_xlabel("Endpoint count", color=theme["text_secondary"])
    ax.tick_params(axis="y", colors=theme["text_primary"], labelsize=10)
    ax.tick_params(axis="x", colors=theme["text_primary"], labelsize=9)


def draw_length_panel(ax, summary, theme):
    style_panel(ax, theme)
    ax.hist(
        summary["route_lengths_km"],
        bins=24,
        color=theme["route_color"],
        alpha=0.75,
        edgecolor=theme["panel_facecolor"],
    )
    ax.set_title("Route Length Distribution", loc="left", fontsize=11, fontweight="bold", pad=8)
    ax.set_xlabel("Distance (km)", color=theme["text_secondary"])
    ax.set_ylabel("Routes", color=theme["text_secondary"])
    ax.tick_params(axis="x", colors=theme["text_primary"], labelsize=9)
    ax.tick_params(axis="y", colors=theme["text_primary"], labelsize=9)


def draw_story_panel(ax, variant, theme):
    ax.axis("off")
    ax.set_facecolor(theme["panel_facecolor"])
    lines = {
        "A": [
            "Poster Notes",
            "Dense intercontinental corridors emerge over",
            "Western Europe, the U.S. east-west spine, and",
            "East/Southeast Asia, revealing classic hub logic.",
        ],
        "B": [
            "Visual Intent",
            "The neon rendering exaggerates overlap and hub",
            "intensity so the route network feels like a",
            "living electrical system wrapped around the globe.",
        ],
        "C": [
            "Reading Guide",
            "This calmer layout balances spectacle with clarity,",
            "which makes it easier to compare the main map",
            "against side charts in a coursework setting.",
        ],
    }[variant]
    y = 0.9
    for index, line in enumerate(lines):
        ax.text(
            0.05,
            y,
            line,
            color=theme["text_primary"] if index == 0 else theme["text_secondary"],
            fontsize=14 if index == 0 else 11,
            fontweight="bold" if index == 0 else "normal",
            transform=ax.transAxes,
        )
        y -= 0.18 if index == 0 else 0.13


def add_header(fig, title, subtitle, theme):
    fig.text(
        0.05,
        0.965,
        title,
        color=theme["text_primary"],
        fontsize=26,
        fontweight="bold",
        ha="left",
        va="top",
    )
    fig.text(
        0.05,
        0.93,
        subtitle,
        color=theme["text_secondary"],
        fontsize=12,
        ha="left",
        va="top",
    )


def add_footer(fig, theme):
    fig.text(
        0.05,
        0.025,
        "Data: OpenFlights airports.dat + routes.dat | Basemap: Natural Earth 10m physical",
        color=theme["text_secondary"],
        fontsize=10,
        ha="left",
    )


def render_variant_a(route_pairs, used_airports, basemap_layers, summary, variant):
    theme = variant["theme"]
    projection = ccrs.Robinson()
    fig = plt.figure(figsize=(22, 12), dpi=220, facecolor=theme["figure_facecolor"])
    grid = GridSpec(
        3,
        5,
        figure=fig,
        width_ratios=[2.0, 2.0, 2.0, 1.35, 1.35],
        height_ratios=[0.35, 1.5, 1.25],
        hspace=0.28,
        wspace=0.18,
    )

    add_header(fig, variant["title"], variant["subtitle"], theme)
    map_ax = add_map_axes(fig, grid[1:, :3], projection, theme)
    draw_map(map_ax, route_pairs, used_airports, basemap_layers, theme, summary["top_hubs"][:12])
    draw_kpi_panel(fig.add_subplot(grid[1, 3:]), summary, theme)
    draw_top_hubs_panel(fig.add_subplot(grid[2, 3]), summary, theme)
    draw_length_panel(fig.add_subplot(grid[2, 4]), summary, theme)
    add_footer(fig, theme)
    return fig


def render_variant_ab(route_pairs, used_airports, basemap_layers, summary, variant):
    theme = variant["theme"]
    projection = ccrs.Robinson()
    fig = plt.figure(figsize=(22, 12), dpi=220, facecolor=theme["figure_facecolor"])
    grid = GridSpec(
        4,
        5,
        figure=fig,
        width_ratios=[2.1, 2.1, 2.1, 1.45, 1.45],
        height_ratios=[0.12, 1.0, 1.0, 1.0],
        hspace=0.42,
        wspace=0.26,
    )

    map_ax = add_map_axes(fig, grid[1:, :3], projection, theme)
    draw_map(map_ax, route_pairs, used_airports, basemap_layers, theme, summary["top_hubs"][:12])
    draw_kpi_panel(fig.add_subplot(grid[1, 3:]), summary, theme)
    draw_top_hubs_panel(fig.add_subplot(grid[2, 3]), summary, theme)
    draw_length_panel(fig.add_subplot(grid[2, 4]), summary, theme)
    draw_country_panel(fig.add_subplot(grid[3, 3]), summary, theme)
    draw_route_country_panel(fig.add_subplot(grid[3, 4]), summary, theme)
    return fig


def render_variant_b(route_pairs, used_airports, basemap_layers, summary, variant):
    theme = variant["theme"]
    projection = ccrs.Robinson()
    fig = plt.figure(figsize=(22, 12), dpi=220, facecolor=theme["figure_facecolor"])
    grid = GridSpec(4, 4, figure=fig, height_ratios=[0.35, 2.4, 0.9, 0.1], hspace=0.16, wspace=0.15)

    add_header(fig, variant["title"], variant["subtitle"], theme)
    map_ax = add_map_axes(fig, grid[1, :], projection, theme)
    draw_map(map_ax, route_pairs, used_airports, basemap_layers, theme, summary["top_hubs"][:15])
    draw_story_panel(fig.add_subplot(grid[2, 0]), "B", theme)
    draw_top_hubs_panel(fig.add_subplot(grid[2, 1]), summary, theme)
    draw_country_panel(fig.add_subplot(grid[2, 2]), summary, theme)
    draw_length_panel(fig.add_subplot(grid[2, 3]), summary, theme)
    add_footer(fig, theme)
    return fig


def render_variant_c(route_pairs, used_airports, basemap_layers, summary, variant):
    theme = variant["theme"]
    projection = ccrs.Robinson()
    fig = plt.figure(figsize=(20, 13), dpi=220, facecolor=theme["figure_facecolor"])
    grid = GridSpec(4, 4, figure=fig, height_ratios=[0.35, 1.8, 1.0, 0.1], hspace=0.22, wspace=0.2)

    add_header(fig, variant["title"], variant["subtitle"], theme)
    map_ax = add_map_axes(fig, grid[1, :], projection, theme)
    draw_map(map_ax, route_pairs, used_airports, basemap_layers, theme, summary["top_hubs"][:10])
    draw_story_panel(fig.add_subplot(grid[2, 0]), "C", theme)
    draw_top_hubs_panel(fig.add_subplot(grid[2, 1]), summary, theme)
    draw_country_panel(fig.add_subplot(grid[2, 2]), summary, theme)
    draw_length_panel(fig.add_subplot(grid[2, 3]), summary, theme)
    add_footer(fig, theme)
    return fig


def create_variant_figure(variant_key, route_pairs, used_airports, basemap_layers, summary):
    variant = get_render_variants()[variant_key]
    if variant_key == "A":
        return render_variant_a(route_pairs, used_airports, basemap_layers, summary, variant)
    if variant_key == "AB":
        return render_variant_ab(route_pairs, used_airports, basemap_layers, summary, variant)
    if variant_key == "B":
        return render_variant_b(route_pairs, used_airports, basemap_layers, summary, variant)
    return render_variant_c(route_pairs, used_airports, basemap_layers, summary, variant)


def plot_routes(route_pairs, used_airports, output_path: Path, basemap_dir: Path):
    basemap_layers = get_basemap_layers(basemap_dir)
    variant = get_render_variants()["AB"]
    summary = summarize_network(route_pairs, {airport["id"] for airport in used_airports}, {airport["id"]: airport for airport in used_airports})
    fig = render_variant_ab(route_pairs, used_airports, basemap_layers, summary, variant)
    fig.savefig(output_path, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def export_showcase(route_pairs, used_airports, basemap_dir: Path, output_paths):
    basemap_layers = get_basemap_layers(basemap_dir)
    airport_lookup = {airport["id"]: airport for airport in used_airports}
    used_airport_ids = set(airport_lookup.keys())
    summary = summarize_network(route_pairs, used_airport_ids, airport_lookup)

    with PdfPages(output_paths["pdf"]) as pdf:
        for variant_key in ("A", "AB", "B", "C"):
            print(f"Rendering variant {variant_key}...")
            fig = create_variant_figure(
                variant_key,
                route_pairs,
                used_airports,
                basemap_layers,
                summary,
            )
            fig.savefig(
                output_paths[variant_key],
                bbox_inches="tight",
                facecolor=fig.get_facecolor(),
            )
            pdf.savefig(fig, bbox_inches="tight", facecolor=fig.get_facecolor())
            plt.close(fig)


def main():
    base_dir = Path(__file__).resolve().parent
    airports_path = base_dir / AIRPORTS_FILE
    routes_path = base_dir / ROUTES_FILE
    basemap_dir = base_dir / BASEMAP_DIR
    output_paths = build_output_paths(base_dir)

    if not airports_path.exists():
        raise FileNotFoundError(f"Airport data file not found: {airports_path}")
    if not routes_path.exists():
        raise FileNotFoundError(f"Routes data file not found: {routes_path}")

    missing_basemap_files = [
        path for path in get_basemap_layers(basemap_dir).values() if not path.exists()
    ]
    if missing_basemap_files:
        missing = ", ".join(str(path) for path in missing_basemap_files)
        raise FileNotFoundError(f"Basemap shapefile not found: {missing}")

    airports, skipped_airports = load_airports(airports_path)
    route_pairs, used_airport_ids, route_stats = load_routes(routes_path, airports)
    used_airports = [airports[airport_id] for airport_id in used_airport_ids]

    if not route_pairs:
        raise RuntimeError("No valid routes were found for plotting.")

    print("Starting showcase export...")
    print(f"Drawing {len(route_pairs)} routes...")
    print(f"Drawing {len(used_airports)} airports...")
    export_showcase(route_pairs, used_airports, basemap_dir, output_paths)

    # Keep a default single-image output for backward compatibility.
    plot_routes(route_pairs, used_airports, output_paths["default"], basemap_dir)

    print(f"Loaded airports: {len(airports)}")
    print(f"Skipped airports: {skipped_airports}")
    print(f"Valid routes plotted: {len(route_pairs)}")
    print(f"Airports used in routes: {len(used_airports)}")
    print(f"Skipped routes with missing airport ID: {route_stats['skipped_missing_id']}")
    print(f"Skipped routes with unknown airport: {route_stats['skipped_missing_airport']}")
    print(f"Skipped invalid route rows: {route_stats['skipped_invalid_row']}")
    print(f"PNG outputs saved to: {output_paths['A']}, {output_paths['AB']}, {output_paths['B']}, {output_paths['C']}")
    print(f"PDF output saved to: {output_paths['pdf']}")


if __name__ == "__main__":
    main()
