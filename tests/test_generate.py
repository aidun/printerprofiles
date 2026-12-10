"""Tests for the generator logic.

Usage:  python3 -m unittest discover -s tests -v
"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import generate  # noqa: E402
from bambulib import Library  # noqa: E402


class TestHelpers(unittest.TestCase):
    def test_fmt_drops_trailing_zero(self):
        self.assertEqual(generate.fmt(21.0), "21")
        self.assertEqual(generate.fmt(12.649), "12.6")

    def test_per_variant_pads_with_nil(self):
        self.assertEqual(generate.per_variant(0.98, 1), ["0.98"])
        self.assertEqual(generate.per_variant(0.98, 2), ["0.98", "nil"])

    def test_scale_keeps_array_format(self):
        self.assertEqual(generate.scale(["200", "350"], 0.5), ["100", "175"])
        self.assertEqual(generate.scale("200", 0.5), "100")

    def test_scale_leaves_text_untouched(self):
        self.assertEqual(generate.scale("aligned", 2.0), "aligned")


class TestLibrary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lib = Library()

    def test_inheritance_is_resolved(self):
        # layer_height is not in the leaf profile but in its parent chain.
        values = self.lib.resolved(self.lib.processes, "0.20mm Standard @BBL X1C")
        self.assertEqual(values["layer_height"], "0.2")

    def test_filament_base_is_machine_specific(self):
        self.assertEqual(
            self.lib.filament_base("Generic PETG", "Bambu Lab H2C 0.4 nozzle"),
            "Generic PETG @BBL H2C 0.4 nozzle")
        self.assertEqual(
            self.lib.filament_base("Generic PLA", "Bambu Lab X1 Carbon 0.4 nozzle"),
            "Generic PLA")

    def test_process_base_stays_within_machine_limits(self):
        # With a 0.2 mm nozzle the H2C offers at most 0.12 mm; the target of
        # 0.14 mm must snap downwards instead of setting an invalid height.
        name, height = self.lib.process_base(
            "Bambu Lab H2C 0.2 nozzle", 0.14, ["Draft", "Standard"])
        self.assertLessEqual(height, 0.12)
        self.assertIn("H2C", name)

    def test_process_base_hits_exactly_when_available(self):
        _, height = self.lib.process_base(
            "Bambu Lab X1 Carbon 0.4 nozzle", 0.12, ["High Quality"])
        self.assertAlmostEqual(height, 0.12)

    def test_extruder_variants_are_unique(self):
        variants = generate.variants(self.lib, "Bambu Lab H2C 0.4 nozzle")
        self.assertEqual(variants, ["Direct Drive Standard", "Direct Drive High Flow",
                                    "Direct Drive E3D High Flow"])
        self.assertEqual(generate.variants(self.lib, "Bambu Lab A1 0.4 nozzle"),
                         ["Direct Drive Standard"])
        self.assertEqual(generate.variants(self.lib, "Bambu Lab H3C 0.4 nozzle"),
                         ["Direct Drive Standard", "Direct Drive High Flow"])


class TestSources(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.printers, cls.filaments, cls.levels = generate.load_sources()
        cls.lib = Library()

    def test_all_printers_and_nozzles_present(self):
        self.assertEqual(set(self.printers),
                         {"h2c", "h3c", "x2d", "x1c", "p1s", "p1p", "a1", "a1mini"})
        for printer in self.printers.values():
            self.assertEqual(printer["nozzles"], ["0.2", "0.4", "0.6"])

    def test_every_filament_is_complete(self):
        keys = {"id", "label", "order", "short", "brand", "material", "base",
                "abrasive", "hardened", "transparent", "flexible", "status",
                "drying", "storage", "nozzles", "description"}
        orders = []
        for key, filament in self.filaments.items():
            self.assertTrue(keys <= set(filament), f"{key} is missing keys")
            self.assertEqual(filament["id"], key)
            self.assertIn(filament["brand"], {"SUNLU", "eSUN", "Geeetech", "Bambu Lab"})
            self.assertIn(filament["material"],
                          {"PLA", "PETG", "PETG-CF", "TPU", "ABS", "ASA", "ASA-CF", "PA6-CF"})
            orders.append(filament["order"])
        self.assertEqual(orders, list(range(1, len(self.filaments) + 1)))

    def test_glow_filaments_exclude_the_02_nozzle(self):
        # Strontium aluminate reliably clogs the 0.2 mm nozzle.
        glow = [k for k, f in self.filaments.items() if "Glow" in f["label"]]
        self.assertEqual(len(glow), 4)
        for key in glow:
            self.assertNotIn("0.2", self.filaments[key]["nozzles"])
            self.assertTrue(self.filaments[key]["abrasive"])
            self.assertTrue(self.filaments[key]["hardened"])

    def test_flexible_filaments_exclude_the_02_nozzle(self):
        # Soft filament buckles instead of feeding; Bambu ships no TPU base
        # profile for the 0.2 mm nozzle on any machine.
        flexible = [k for k, f in self.filaments.items() if f["flexible"]]
        self.assertEqual(flexible, ["sunlu-tpu"])
        for key in flexible:
            self.assertNotIn("0.2", self.filaments[key]["nozzles"])
            self.assertFalse(self.filaments[key]["abrasive"], key)

    def test_fibre_filled_filaments_need_a_hardened_nozzle(self):
        # Chopped fibre wears brass. Bambu's own ASA-CF profile claims
        # required_nozzle_HRC = 3, which this repository deliberately ignores:
        # every fibre-filled material is marked abrasive and locks 0.2 mm,
        # for which the library ships no profile anyway.
        fibre = sorted(k for k, f in self.filaments.items()
                       if f["material"].endswith("-CF"))
        self.assertEqual(fibre, ["bambu-asa-cf", "bambu-petg-cf", "esun-petg-cf", "sunlu-pa6-cf"])
        for key in fibre:
            self.assertTrue(self.filaments[key]["abrasive"], key)
            self.assertTrue(self.filaments[key]["hardened"], key)
            self.assertEqual(self.filaments[key]["nozzles"], ["0.4", "0.6"], key)

    def test_petg_keeps_layer_lines_even(self):
        # Visible PETG layer lines come from layers that differ: a fan that
        # swings with the layer time changes the gloss, a cooling slowdown on
        # the outer wall its width. Every PETG keeps the outer wall at speed;
        # unfilled PETG also holds the fan within 10 points. Fibre-filled PETG
        # keeps the vendor fan range, its matte surface hides the gloss.
        petg = [k for k, f in self.filaments.items() if f["material"].startswith("PETG")]
        self.assertEqual(len(petg), 12)
        for key in petg:
            cooling = self.filaments[key]["cooling"]
            self.assertIs(cooling.get("no_slow_down_for_cooling_on_outwalls"), True, key)
            if self.filaments[key]["material"] == "PETG":
                self.assertLessEqual(cooling["fan_max_speed"] - cooling["fan_min_speed"], 10, key)
        for key, filament in self.filaments.items():
            if key not in petg:
                self.assertNotIn("no_slow_down_for_cooling_on_outwalls", filament["cooling"], key)

    def test_chamber_materials_skip_the_a1_mini(self):
        # ABS, ASA and ASA-CF shrink on cooling and need a closed chamber;
        # Bambu releases no base profile for any of them on the A1 mini.
        for key, filament in self.filaments.items():
            if filament["material"] in {"ABS", "ASA", "ASA-CF"}:
                self.assertNotIn("a1mini",
                                 generate.released_for(filament, self.printers), key)
                self.assertGreaterEqual(filament["temperature"]["bed"], 90, key)

    def test_silk_pla_has_no_02_profile_in_the_library(self):
        # 'Generic PLA Silk' is the only base profile for silk PLA, and the
        # library ships no 0.2 mm variant of it on any of the six machines.
        # The restriction is the library's, not a trait of the material.
        silk = [k for k, f in self.filaments.items()
                if f["base"] == "Generic PLA Silk"]
        self.assertEqual(silk, ["geeetech-pla-silk"])
        for key in silk:
            self.assertEqual(self.filaments[key]["nozzles"], ["0.4", "0.6"], key)
            for printer in self.printers.values():
                machine = printer["machine_name"].format(n="0.2")
                with self.assertRaises(KeyError):
                    self.lib.filament_base("Generic PLA Silk", machine)

    def test_every_other_filament_covers_all_three_nozzles(self):
        # Only four documented reasons may drop the 0.2 mm nozzle: abrasive
        # (glow and fibre-filled), flexible (TPU) and a missing base profile
        # (silk, see above). Everything else carries all three.
        for key, filament in self.filaments.items():
            if filament["abrasive"] or filament["flexible"]:
                continue
            if filament["base"] == "Generic PLA Silk":
                continue
            self.assertEqual(filament["nozzles"], ["0.2", "0.4", "0.6"], key)

    def test_transparent_variants_run_hotter_and_slower(self):
        # Clarity comes from the print, not the pigment: more heat, less flow,
        # markedly less cooling than the opaque material of the same family.
        pairs = (
            ("sunlu-pla", "sunlu-pla-transparent"),
            ("sunlu-petg", "sunlu-petg-transparent"),
            ("esun-petg", "esun-petg-transparent"),
            ("bambu-pla-basic", "bambu-pla-translucent"),
            ("bambu-petg-hf", "bambu-petg-translucent"),
        )
        for opaque_key, clear_key in pairs:
            opaque, clear = self.filaments[opaque_key], self.filaments[clear_key]
            self.assertTrue(clear["transparent"])
            self.assertFalse(opaque["transparent"])
            self.assertGreaterEqual(clear["temperature"]["nozzle"],
                                    opaque["temperature"]["nozzle"] + 5, clear_key)
            self.assertLess(clear["volumetric_flow"]["0.4"],
                            opaque["volumetric_flow"]["0.4"], clear_key)
            self.assertLess(clear["cooling"]["fan_max_speed"],
                            opaque["cooling"]["fan_max_speed"], clear_key)
            # Clarity is never bought with extra material: the flow ratio stays
            # the one of the opaque sibling. Heat, volumetric flow and cooling
            # carry the adjustment, and those are asserted above.
            self.assertEqual(clear["flow"]["ratio"],
                             opaque["flow"]["ratio"], clear_key)

    def test_temperature_windows_are_consistent(self):
        for filament in self.filaments.values():
            t = filament["temperature"]
            self.assertLess(t["range_low"], t["range_high"])
            self.assertLessEqual(t["range_low"], t["nozzle"])
            self.assertLessEqual(t["nozzle"], t["range_high"])

    def test_levels_increase_in_layer_height(self):
        for nozzle in ("0.2", "0.4", "0.6"):
            heights = [self.levels[level]["layer_height"][nozzle]
                       for level in ("quality", "normal", "fast")]
            self.assertEqual(heights, sorted(heights))

    def test_visible_surface_settings_cost_no_time(self):
        # Quality and Normal carry what shows on the part without slowing the
        # print; Fast stays on Bambu's values. Only Quality uses Arachne.
        surface = {
            "seam_placement_away_from_overhangs": "1",
            "reduce_crossing_wall": "1",
        }
        for level_id in ("quality", "normal"):
            params = self.levels[level_id]["parameters"]
            for key, value in surface.items():
                self.assertEqual(params.get(key), value, f"{level_id} {key}")
        for key in surface:
            self.assertNotIn(key, self.levels["fast"]["parameters"])
        self.assertEqual(self.levels["quality"]["parameters"]["wall_generator"], "arachne")
        for level_id in ("quality", "normal"):
            self.assertEqual(
                self.levels[level_id]["parameters"]["smooth_speed_discontinuity_area"], "0")
        # The outer wall between two inner walls needs three walls; with two,
        # every travel would start on the outer wall.
        self.assertEqual(self.levels["quality"]["parameters"]["wall_infill_order"],
                         "inner-outer-inner wall/infill")
        self.assertNotIn("wall_infill_order", self.levels["normal"]["parameters"])
        self.assertNotIn("wall_generator", self.levels["normal"]["parameters"])
        # No scarf seam: its ramp ran out beside cut-outs and left streaks.
        for level_id in ("quality", "normal", "fast"):
            self.assertNotIn("override_filament_scarf_seam_setting",
                             self.levels[level_id]["parameters"])


class TestGeneratedPresets(unittest.TestCase):
    """Checks the outcome of a complete run."""

    @classmethod
    def setUpClass(cls):
        cls.lib = Library()
        cls.printers, cls.filaments, cls.levels = generate.load_sources()

    def test_preset_counts(self):
        filament = sum(len(f["nozzles"]) * len(generate.released_for(f, self.printers))
                       for f in self.filaments.values())
        # Every level exists twice: plain and with supports.
        process = len(self.printers) * 3 * len(self.levels) * 2
        self.assertEqual((filament, process), (624, 144))

    def test_verified_reference_preset_is_reproduced(self):
        # Values confirmed on the machine for SUNLU PETG Glow, H2C, 0.4 mm.
        _, preset, _ = generate.build_filament(
            self.lib, "h2c", self.printers["h2c"], self.filaments["sunlu-petg-glow"], "0.4")
        self.assertEqual(preset["inherits"], "Generic PETG @BBL H2C 0.4 nozzle")
        self.assertEqual(preset["filament_flow_ratio"], ["0.98", "nil", "nil"])
        self.assertEqual(preset["filament_max_volumetric_speed"], ["12.6", "nil", "nil"])
        self.assertEqual(preset["nozzle_temperature_range_low"], ["245"])
        self.assertEqual(preset["nozzle_temperature_range_high"], ["250"])
        self.assertEqual(preset["hot_plate_temp_initial_layer"], ["75"])
        self.assertEqual(preset["temperature_vitrification"], ["71"])
        # Confirmed at 10 %; raised to 20 % for even layer lines, not yet
        # printed again.
        self.assertEqual(preset["fan_min_speed"], ["20"])
        self.assertEqual(preset["fan_max_speed"], ["30"])
        self.assertEqual(preset["no_slow_down_for_cooling_on_outwalls"], ["1"])

    def test_optional_retraction_covers_every_variant(self):
        # Confirmed on the machine for SUNLU PETG, H2C, 0.4 mm, level Normal.
        _, preset, _ = generate.build_filament(
            self.lib, "h2c", self.printers["h2c"], self.filaments["sunlu-petg"], "0.4")
        self.assertEqual(preset["nozzle_temperature"], ["240"])
        self.assertEqual(preset["filament_retraction_length"], ["0.8"] * 3)
        self.assertEqual(preset["filament_wipe_distance"], ["2"] * 3)
        # Same fix for the matte variant, reported stringing on White.
        _, preset, _ = generate.build_filament(
            self.lib, "h2c", self.printers["h2c"], self.filaments["sunlu-petg-matte"], "0.4")
        self.assertEqual(preset["nozzle_temperature"], ["240"])
        self.assertEqual(preset["filament_z_hop"], ["0.2"])
        self.assertEqual(preset["filament_retraction_length"], ["0.8"] * 3)
        self.assertEqual(preset["filament_wipe_distance"], ["2"] * 3)
        # Glow keeps its measured temperature and takes only the retraction.
        _, preset, _ = generate.build_filament(
            self.lib, "h2c", self.printers["h2c"], self.filaments["sunlu-petg-glow"], "0.4")
        self.assertEqual(preset["nozzle_temperature"], ["248"])
        self.assertEqual(preset["filament_retraction_length"], ["0.8"] * 3)
        self.assertEqual(preset["filament_wipe_distance"], ["2"] * 3)
        # Without the keys the base value stays.
        _, preset, _ = generate.build_filament(
            self.lib, "h2c", self.printers["h2c"], self.filaments["sunlu-petg-2"], "0.4")
        self.assertNotIn("filament_retraction_length", preset)

    def test_every_base_resolves_for_every_machine(self):
        # A missing base would only surface at generation time; the one gap the
        # library really has is Bambu PLA Glow with a 0.2 mm nozzle, and that
        # combination is excluded by the glow rule anyway.
        for filament in self.filaments.values():
            for printer_id in generate.released_for(filament, self.printers):
                printer = self.printers[printer_id]
                for nozzle in filament["nozzles"]:
                    machine = generate.machine_name(printer, nozzle)
                    base = self.lib.filament_base(filament["base"], machine)
                    self.assertTrue(base.startswith(filament["base"]))

    def test_printer_restrictions_match_the_library(self):
        # The optional 'printers' key states intent; this test proves it. A
        # material must list exactly those printers whose base profile the
        # library actually releases for every nozzle the material allows —
        # neither one too few nor one too many.
        for key, filament in self.filaments.items():
            available = []
            for printer_id, printer in self.printers.items():
                ok = True
                for nozzle in filament["nozzles"]:
                    machine = generate.machine_name(printer, nozzle)
                    try:
                        base = self.lib.filament_base(filament["base"], machine)
                    except KeyError:
                        ok = False
                        break
                    allowed = self.lib.resolved(
                        self.lib.filaments, base).get("compatible_printers") or []
                    if machine not in allowed:
                        ok = False
                        break
                if ok:
                    available.append(printer_id)
            self.assertEqual(generate.released_for(filament, self.printers),
                             available, key)

    def test_bambu_filaments_inherit_their_own_family(self):
        for filament in self.filaments.values():
            if filament["brand"] == "Bambu Lab":
                self.assertEqual(filament["base"], filament["label"])
            else:
                self.assertIn(filament["base"],
                              {"Generic PLA", "Generic PLA Silk", "Generic PETG",
                               "Generic PETG-CF", "Generic PA-CF", "Generic TPU", "Generic ABS"})

    def test_volumetric_flow_scales_with_the_printer(self):
        values = {}
        for key in ("h2c", "x1c", "a1mini"):
            _, preset, _ = generate.build_filament(
                self.lib, key, self.printers[key], self.filaments["sunlu-pla"], "0.4")
            values[key] = float(preset["filament_max_volumetric_speed"][0])
        self.assertGreater(values["h2c"], values["x1c"])
        self.assertGreater(values["x1c"], values["a1mini"])

    def test_volumetric_flow_caps_follow_the_library(self):
        # Where the library states a ceiling below the scaled X1C value, the
        # material carries it in 'volumetric_flow_cap'. The numbers are not
        # hand-written: every one of them is checked against the base profile.
        capped = {k: f for k, f in self.filaments.items()
                  if "volumetric_flow_cap" in f}
        self.assertEqual(sorted(capped), ["bambu-petg-cf", "esun-petg-cf"])
        for key, filament in capped.items():
            for printer_id, cap in filament["volumetric_flow_cap"].items():
                self.assertIn(printer_id, self.printers, key)
                printer = self.printers[printer_id]
                for nozzle in filament["nozzles"]:
                    machine = generate.machine_name(printer, nozzle)
                    base = self.lib.filament_base(filament["base"], machine)
                    stated = float(self.lib.resolved(
                        self.lib.filaments,
                        base)["filament_max_volumetric_speed"][0])
                    self.assertEqual(cap, stated, f"{key} {printer_id} {nozzle}")
                    # A cap that does not bite would only be noise.
                    self.assertLess(cap,
                                    filament["volumetric_flow"][nozzle]
                                    * printer["flow_factor"],
                                    f"{key} {printer_id} {nozzle}")
                    _, preset, _ = generate.build_filament(
                        self.lib, printer_id, printer, filament, nozzle)
                    self.assertEqual(
                        preset["filament_max_volumetric_speed"][0],
                        generate.fmt(cap), f"{key} {printer_id} {nozzle}")

    def test_process_preset_inherits_the_base_array_format(self):
        _, preset, _ = generate.build_process(
            self.lib, "h2c", self.printers["h2c"], "0.4", "quality", self.levels["quality"])
        base = self.lib.resolved(self.lib.processes, preset["inherits"])
        self.assertEqual(len(preset["outer_wall_speed"]), len(base["outer_wall_speed"]))

    def test_quality_is_slower_than_fast(self):
        speed = {}
        for level in ("quality", "fast"):
            _, preset, _ = generate.build_process(
                self.lib, "x1c", self.printers["x1c"], "0.4", level, self.levels[level])
            speed[level] = float(preset["outer_wall_speed"][0])
        self.assertLess(speed["quality"], speed["fast"])


class TestSupportPresets(unittest.TestCase):
    """The support variant of each level: firm trees that still come off."""

    @classmethod
    def setUpClass(cls):
        cls.lib = Library()
        cls.printers, _, cls.levels = generate.load_sources()
        cls.support = generate.load_support()

    def build(self, printer_id, nozzle, level_id, support=None):
        return generate.build_process(
            self.lib, printer_id, self.printers[printer_id], nozzle,
            level_id, self.levels[level_id], support)

    def test_plain_levels_leave_supports_off(self):
        # Whether a part needs supports depends on the model, not on the
        # level — the plain presets must not touch the setting at all.
        _, preset, meta = self.build("x1c", "0.4", "normal")
        self.assertFalse(any("support" in key for key in preset))
        self.assertFalse(meta["support"])

    def test_support_variant_sets_every_parameter(self):
        name, preset, meta = self.build("x1c", "0.4", "normal", self.support)
        self.assertEqual(name, "Normal + Stützen X1C 0.4")
        self.assertTrue(meta["support"])
        self.assertEqual(preset["enable_support"], "1")
        self.assertEqual(preset["support_interface_top_layers"], "3")
        self.assertEqual(preset["support_interface_spacing"], "0.3")
        self.assertEqual(preset["support_object_xy_distance"], "0.8")
        self.assertEqual(preset["tree_support_wall_count"], "2")
        # Every overhang gets support; critical-only left a sleeve sagging.
        self.assertNotIn("support_critical_regions_only", preset)
        self.assertEqual(preset["support_on_build_plate_only"], "1")
        self.assertEqual(preset["support_interface_speed"], ["50", "50"])

    def test_interface_is_slowed_and_not_ironed_everywhere(self):
        # The underside is a copy of the top interface layer. Every support
        # preset lays it at 50 mm/s, one entry per extruder variant. Ironing
        # stays off: Bambu Studio crashes on it with a sparse interface.
        for printer_id, printer in self.printers.items():
            for nozzle in printer["nozzles"]:
                for level_id in self.levels:
                    _, preset, _ = self.build(printer_id, nozzle, level_id, self.support)
                    self.assertNotIn("enable_support_ironing", preset, preset["name"])
                    base = self.lib.resolved(self.lib.processes, preset["inherits"])
                    self.assertEqual(len(preset["support_interface_speed"]),
                                     len(base["support_interface_speed"]), preset["name"])
                    self.assertEqual(set(preset["support_interface_speed"]), {"50"},
                                     preset["name"])

    def test_support_variant_keeps_the_level_geometry(self):
        _, plain, _ = self.build("h2c", "0.6", "fast")
        _, support, _ = self.build("h2c", "0.6", "fast", self.support)
        for key, value in plain.items():
            if key not in ("name", "print_settings_id"):
                self.assertEqual(support[key], value, key)

    def test_support_type_and_angle_are_inherited(self):
        # Tree(auto) and the 30° threshold are Bambu's defaults; overriding
        # them would only freeze today's values.
        _, preset, _ = self.build("a1", "0.4", "quality", self.support)
        for key in ("support_type", "support_threshold_angle"):
            self.assertNotIn(key, preset)
        base = self.lib.resolved(self.lib.processes, preset["inherits"])
        self.assertEqual(base["support_type"], "tree(auto)")

    def test_z_gap_follows_the_layer_height_by_inheritance(self):
        # The gap under the part decides how cleanly the support comes off.
        # Bambu ties it to the layer height and caps it at 0.2 mm, in every
        # profile of the library. Inheriting is therefore enough; this test
        # proves the rule holds for every preset the generator writes.
        for printer_id, printer in self.printers.items():
            for nozzle in printer["nozzles"]:
                for level_id in self.levels:
                    _, preset, _ = self.build(printer_id, nozzle, level_id, self.support)
                    self.assertNotIn("support_top_z_distance", preset)
                    base = self.lib.resolved(self.lib.processes, preset["inherits"])
                    height = float(preset["layer_height"])
                    expected = min(height, 0.2)
                    for key in ("support_top_z_distance", "support_bottom_z_distance"):
                        self.assertAlmostEqual(float(base[key]), expected, places=3,
                                               msg=f"{preset['name']} {key}")


class TestStandalonePresets(unittest.TestCase):
    """Written presets carry the resolved base, so the CLI needs no library."""

    @classmethod
    def setUpClass(cls):
        cls.lib = Library()
        cls.printers, cls.filaments, cls.levels = generate.load_sources()

    def test_filament_is_resolved_and_detached(self):
        _, delta, _ = generate.build_filament(
            self.lib, "h2c", self.printers["h2c"], self.filaments["sunlu-petg-glow"], "0.4")
        preset = generate.flatten(self.lib, self.lib.filaments, delta)
        base = self.lib.resolved(self.lib.filaments, delta["inherits"])
        self.assertEqual(preset["inherits"], "")
        self.assertEqual(preset["from"], "User")
        for key in generate.SYSTEM_ONLY:
            self.assertNotIn(key, preset)
        self.assertLessEqual(set(base) - set(generate.SYSTEM_ONLY), set(preset))
        # Values this repository does not set come from the base unchanged.
        self.assertEqual(preset["filament_vendor"], base["filament_vendor"])
        self.assertEqual(preset["filament_id"], base["filament_id"])
        # Own values win; 'nil' keeps the base entry of that variant.
        self.assertEqual(preset["nozzle_temperature"], ["248"])
        self.assertEqual(preset["filament_flow_ratio"], ["0.98", "0.97", "0.97"])
        self.assertEqual(preset["filament_max_volumetric_speed"], ["12.6", "12", "12"])
        self.assertEqual(preset["compatible_printers"], ["Bambu Lab H2C 0.4 nozzle"])

    def test_nil_falls_back_to_a_single_base_entry(self):
        lib = self.lib
        delta = {"inherits": "Generic PLA", "filament_flow_ratio": ["0.9", "nil"]}
        preset = generate.flatten(lib, lib.filaments, delta)
        single = lib.resolved(lib.filaments, "Generic PLA")["filament_flow_ratio"]
        self.assertEqual(preset["filament_flow_ratio"], ["0.9", single[0]])

    def test_process_is_resolved_and_detached(self):
        _, delta, _ = generate.build_process(
            self.lib, "x1c", self.printers["x1c"], "0.4", "normal", self.levels["normal"])
        preset = generate.flatten(self.lib, self.lib.processes, delta)
        base = self.lib.resolved(self.lib.processes, delta["inherits"])
        self.assertEqual(preset["inherits"], "")
        self.assertEqual(preset["support_type"], base["support_type"])
        self.assertEqual(preset["wall_loops"], delta["wall_loops"])

    def test_dist_holds_no_inheritance(self):
        for path in (ROOT / "dist").rglob("*.json"):
            if path.name == "_index.json":
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(data["inherits"], "", path.name)


class TestDistIsCurrent(unittest.TestCase):
    def test_index_describes_every_file(self):
        index = json.loads((ROOT / "dist" / "_index.json").read_text(encoding="utf-8"))
        files = {p.name for p in (ROOT / "dist").rglob("*.json") if p.name != "_index.json"}
        self.assertEqual({e["name"] + ".json" for e in index["presets"]}, files)


if __name__ == "__main__":
    unittest.main()
