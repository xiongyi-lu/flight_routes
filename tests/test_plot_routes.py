import unittest
from pathlib import Path

import plot_routes


class PlotRoutesConfigTests(unittest.TestCase):
    def test_get_basemap_layers_returns_expected_shapefiles(self):
        base_dir = Path(__file__).resolve().parents[1]

        layers = plot_routes.get_basemap_layers(base_dir / "10m_physical")

        self.assertEqual(
            set(layers.keys()),
            {"ocean", "land", "coastline"},
        )
        for path in layers.values():
            self.assertTrue(path.exists())
            self.assertEqual(path.suffix, ".shp")

    def test_build_map_style_contains_required_sections(self):
        style = plot_routes.build_map_style()

        self.assertIn("figure_facecolor", style)
        self.assertIn("route", style)
        self.assertIn("airport", style)
        self.assertIn("title", style)
        self.assertIn("background_layers", style)
        self.assertEqual(style["route"]["zorder"], 4)
        self.assertEqual(style["airport"]["zorder"], 5)

    def test_get_render_variants_contains_three_styles(self):
        variants = plot_routes.get_render_variants()

        self.assertEqual(set(variants.keys()), {"A", "AB", "B", "C"})
        self.assertEqual(variants["A"]["title"], "A | Poster Dashboard")
        self.assertEqual(variants["AB"]["title"], "AB | Neon Poster Dashboard")
        self.assertEqual(variants["B"]["title"], "B | Neon Network")
        self.assertEqual(variants["C"]["title"], "C | Analytical Atlas")

    def test_build_output_paths_uses_expected_names(self):
        base_dir = Path("D:/Code/airplane")

        outputs = plot_routes.build_output_paths(base_dir)

        self.assertTrue(str(outputs["A"]).endswith("flight_routes_variant_a.png"))
        self.assertTrue(str(outputs["AB"]).endswith("flight_routes_variant_ab.png"))
        self.assertTrue(str(outputs["B"]).endswith("flight_routes_variant_b.png"))
        self.assertTrue(str(outputs["C"]).endswith("flight_routes_variant_c.png"))
        self.assertTrue(str(outputs["pdf"]).endswith("flight_routes_showcase.pdf"))

    def test_summarize_network_returns_expected_keys(self):
        airports = {
            "1": {
                "name": "Alpha",
                "latitude": 0.0,
                "longitude": 0.0,
                "country": "United Kingdom",
            },
            "2": {
                "name": "Beta",
                "latitude": 10.0,
                "longitude": 10.0,
                "country": "United States",
            },
        }
        route_pairs = [(airports["1"], airports["2"])]
        used_airport_ids = {"1", "2"}

        summary = plot_routes.summarize_network(route_pairs, used_airport_ids, airports)

        self.assertIn("top_hubs", summary)
        self.assertIn("route_lengths_km", summary)
        self.assertIn("airport_countries", summary)
        self.assertIn("route_countries", summary)
        self.assertIn("kpi_cards", summary)
        self.assertEqual(len(summary["top_hubs"]), 2)
        self.assertEqual(len(summary["route_lengths_km"]), 1)
        self.assertEqual(summary["airport_countries"][0]["label"], "England")

    def test_prepare_ranked_barh_data_keeps_label_value_alignment(self):
        items = [
            {"label": "A", "count": 10},
            {"label": "B", "count": 7},
            {"label": "C", "count": 4},
        ]

        labels, counts, positions = plot_routes.prepare_ranked_barh_data(items, 3)

        self.assertEqual(labels, ["C", "B", "A"])
        self.assertEqual(counts, [4, 7, 10])
        self.assertEqual(positions, [0, 1, 2])


if __name__ == "__main__":
    unittest.main()
