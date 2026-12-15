"""Source asset sheet validation and deterministic crop regressions."""
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

import prepare_asset_sheet as sheet
import render_draw_on as draw


class AssetSheetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def manifest(self, count, rows, columns):
        outer = gutter = safe = 16
        cell_width = cell_height = 64
        width = 2 * outer + columns * cell_width + (columns - 1) * gutter
        height = 2 * outer + rows * cell_height + (rows - 1) * gutter
        source = np.full((height, width, 4), [232, 223, 207, 255], np.uint8)
        cells = []
        rects = sheet.crop_rects(width, height, rows, columns, outer, gutter)
        for index, ((row, column), rect) in enumerate(rects.items()):
            x, y, w, h = rect
            mask = np.zeros((height, width), np.uint8)
            mask[y + safe + 2:y + h - safe - 2, x + safe + 2:x + w - safe - 2] = 255
            source[mask > 0] = [30 + index, 40, 50, 255]
            mask_name = f"mask-{index}.png"
            Image.fromarray(mask).save(self.root / mask_name)
            cells.append({
                "id": f"cell-{count}-{index}",
                "row": row,
                "column": column,
                "cropRect": rect,
                "contentMaskFile": mask_name,
                "outputFile": f"cells/cell-{count}-{index}.png",
                "outputMaskFile": f"cells/cell-{count}-{index}-mask.png",
                "semanticObjectId": f"object-{index}",
                "targetPanelId": "panel",
                "targetRegionId": f"region-{index}",
            })
        Image.fromarray(source).save(self.root / f"sheet-{count}.png")
        return {"sourceAssets": [{
            "id": f"sheet-{count}",
            "mode": "single" if count == 1 else "grid",
            "file": f"sheet-{count}.png",
            "size": [width, height],
            "backgroundColor": "#E8DFCF",
            "rows": rows,
            "columns": columns,
            "outerPaddingPx": outer,
            "gutterPx": gutter,
            "cellSafeInsetPx": safe,
            "cells": cells,
        }]}

    def test_single_three_six_nine_layouts_validate_and_crop(self):
        for count, rows, columns in [(1, 1, 1), (3, 1, 3), (3, 3, 1),
                                     (6, 2, 3), (6, 3, 2), (9, 3, 3)]:
            with self.subTest(count=count, rows=rows, columns=columns):
                manifest = self.manifest(count, rows, columns)
                original = (self.root / f"sheet-{count}.png").read_bytes()
                written = sheet.validate_source_assets(manifest, self.root, write_outputs=True)
                self.assertEqual(len(written), count * 2)
                self.assertEqual((self.root / f"sheet-{count}.png").read_bytes(), original)
                for cell in manifest["sourceAssets"][0]["cells"]:
                    with Image.open(self.root / cell["outputFile"]) as image:
                        self.assertEqual(image.mode, "RGBA")
                        self.assertEqual(image.size, (64, 64))
                        self.assertEqual(image.getextrema()[3][0], 0)
                        self.assertEqual(image.getextrema()[3][1], 255)
                    with Image.open(self.root / cell["outputMaskFile"]) as mask:
                        self.assertEqual(mask.size, (64, 64))

    def test_rejects_unsupported_count_or_geometry(self):
        manifest = self.manifest(3, 1, 3)
        manifest["sourceAssets"][0]["cells"] = manifest["sourceAssets"][0]["cells"][:2]
        with self.assertRaisesRegex(ValueError, "only 1, 3, 6 or 9"):
            sheet.validate_source_assets(manifest, self.root)
        manifest = self.manifest(3, 1, 3)
        manifest["sourceAssets"][0]["rows"] = 3
        manifest["sourceAssets"][0]["columns"] = 1
        with self.assertRaisesRegex(ValueError, "divide into equal cells|cropRect"):
            sheet.validate_source_assets(manifest, self.root)

    def test_rejects_padding_gutter_and_safe_inset_under_sixteen(self):
        for field in ("outerPaddingPx", "gutterPx", "cellSafeInsetPx"):
            with self.subTest(field=field):
                manifest = self.manifest(3, 1, 3)
                manifest["sourceAssets"][0][field] = 15
                with self.assertRaisesRegex(ValueError, field):
                    sheet.validate_source_assets(manifest, self.root)

    def test_rejects_content_touching_crop_or_safe_boundary(self):
        manifest = self.manifest(3, 1, 3)
        cell = manifest["sourceAssets"][0]["cells"][0]
        mask_path = self.root / cell["contentMaskFile"]
        mask = np.array(Image.open(mask_path))
        x, y, _, _ = cell["cropRect"]
        mask[y + 5, x + 5] = 255
        Image.fromarray(mask).save(mask_path)
        with self.assertRaisesRegex(ValueError, "safety inset"):
            sheet.validate_source_assets(manifest, self.root)
        mask[y + 5, x + 5] = 0
        mask[0, 0] = 255
        Image.fromarray(mask).save(mask_path)
        with self.assertRaisesRegex(ValueError, "crosses its crop cell"):
            sheet.validate_source_assets(manifest, self.root)

    def test_rejects_irregular_crop_and_output_overwrite(self):
        manifest = self.manifest(6, 2, 3)
        manifest["sourceAssets"][0]["cells"][0]["cropRect"][2] -= 1
        with self.assertRaisesRegex(ValueError, "cropRect"):
            sheet.validate_source_assets(manifest, self.root)
        manifest = self.manifest(1, 1, 1)
        cell = manifest["sourceAssets"][0]["cells"][0]
        cell["outputFile"] = manifest["sourceAssets"][0]["file"]
        with self.assertRaisesRegex(ValueError, "not overwrite"):
            sheet.validate_source_assets(manifest, self.root)
        manifest = self.manifest(3, 1, 3)
        first, second = manifest["sourceAssets"][0]["cells"][:2]
        first["outputFile"] = second["contentMaskFile"]
        with self.assertRaisesRegex(ValueError, "not overwrite"):
            sheet.validate_source_assets(manifest, self.root, write_outputs=True)
        self.assertFalse((self.root / first["outputMaskFile"]).exists())

    def test_rejects_unmasked_visible_content_in_a_gutter(self):
        manifest = self.manifest(3, 1, 3)
        source_path = self.root / manifest["sourceAssets"][0]["file"]
        source = np.array(Image.open(source_path))
        source[20, 88] = [10, 20, 30, 255]
        Image.fromarray(source).save(source_path)
        with self.assertRaisesRegex(ValueError, "unmasked visible content"):
            sheet.validate_source_assets(manifest, self.root)

    def test_grid_crop_places_cleanly_into_a_draw_on_canvas(self):
        manifest = self.manifest(3, 1, 3)
        sheet.validate_source_assets(manifest, self.root, write_outputs=True)
        cell = manifest["sourceAssets"][0]["cells"][0]
        with Image.open(self.root / cell["outputFile"]) as image:
            rgba = np.array(image)
        with Image.open(self.root / cell["outputMaskFile"]) as image:
            crop_mask = np.array(image) > 0
        canvas = np.full((160, 96, 3), [232, 223, 207], np.uint8)
        full_mask = np.zeros((160, 96), np.uint8)
        x, y = 16, 30
        visible = crop_mask[:64, :64]
        canvas[y:y + 64, x:x + 64][visible] = rgba[:64, :64, :3][visible]
        full_mask[y:y + 64, x:x + 64][visible] = 255
        Image.fromarray(canvas).save(self.root / "panel.png")
        Image.fromarray(full_mask).save(self.root / "panel-ink.png")
        panel = {
            "id": "panel", "file": "panel.png", "startFrame": 0, "endFrame": 90,
            "presentation": "draw-on", "semanticCueIds": ["cue"],
            "drawOutputs": {"video": "panel.mp4", "tipTrack": "panel.tip.json"},
            "drawPlan": {
                "baseColor": "#E8DFCF", "inkMaskFile": "panel-ink.png", "completeFrame": 30,
                "layoutPolicy": {"objectClearancePx": 2, "complexOutlineTargetPx": 3,
                                 "objectOrder": ["object-0"], "overlapExceptions": []},
                "regions": [{"id": "region-0", "semanticObjectId": "object-0",
                             "shape": {"rect": [x, y, 64, 64]}}],
                "annotations": [],
                "events": [
                    {"id": "ink", "kind": "reveal", "revealMode": "ink",
                     "targetIds": ["region-0"], "semanticCueIds": ["cue"],
                     "startFrame": 0, "endFrame": 30},
                    {"id": "hold", "kind": "hold", "targetIds": ["region-0"],
                     "semanticCueIds": ["cue"], "startFrame": 30, "endFrame": 90},
                ],
            },
        }
        frames = list(draw.render_frames(canvas, panel, self.root, None))
        self.assertEqual(len(frames), 90)
        np.testing.assert_array_equal(frames[-1][0][full_mask > 0], canvas[full_mask > 0])

    def full_manifest(self):
        assets = self.manifest(3, 1, 3)
        sheet.validate_source_assets(assets, self.root, write_outputs=True)
        asset = assets["sourceAssets"][0]
        source_path = self.root / asset["file"]
        panel_path = self.root / "panel.png"
        panel_path.write_bytes(source_path.read_bytes())
        union = np.zeros((asset["size"][1], asset["size"][0]), np.uint8)
        regions, events = [], []
        for index, cell in enumerate(asset["cells"]):
            with Image.open(self.root / cell["contentMaskFile"]) as cell_mask:
                union |= np.array(cell_mask, dtype=np.uint8)
            cell["targetPanelId"] = "panel"
            cell["targetRegionId"] = f"region-{index}"
            regions.append({"id": f"region-{index}", "semanticObjectId": f"object-{index}",
                            "shape": {"rect": cell["cropRect"]}})
            events.append({"id": f"ink-{index}", "kind": "reveal", "revealMode": "ink",
                           "targetIds": [f"region-{index}"], "semanticCueIds": ["cue"],
                           "startFrame": index * 10, "endFrame": (index + 1) * 10})
        Image.fromarray(union).save(self.root / "panel-ink.png")
        hand = np.zeros((8, 8, 4), np.uint8)
        hand[2:6, 2:6] = [220, 180, 150, 255]
        Image.fromarray(hand).save(self.root / "hand.png")
        events.append({"id": "hold", "kind": "hold",
                       "targetIds": [region["id"] for region in regions],
                       "semanticCueIds": ["cue"], "startFrame": 30, "endFrame": 90})
        panel = {"id": "panel", "file": "panel.png", "startFrame": 0, "endFrame": 90,
                 "presentation": "draw-on", "semanticCueIds": ["cue"],
                 "drawOutputs": {"video": "panel.mp4", "tipTrack": "panel.tip.json"},
                 "drawPlan": {"baseColor": "#E8DFCF", "inkMaskFile": "panel-ink.png",
                              "completeFrame": 30,
                              "layoutPolicy": {"objectClearancePx": 4,
                                               "complexOutlineTargetPx": 6,
                                               "objectOrder": [f"object-{i}" for i in range(3)],
                                               "overlapExceptions": []},
                              "regions": regions, "annotations": [], "events": events}}
        return {"schemaVersion": 7,
                "canvas": {"width": asset["size"][0], "height": asset["size"][1], "fps": 30},
                "drawingTool": {"file": "hand.png", "sourceSize": [8, 8],
                                "displayWidth": 8, "tipAnchor": [2, 2]},
                "sourceAssets": assets["sourceAssets"], "comicPanels": [panel]}

    def test_manifest_binds_each_cell_to_one_matching_draw_on_region(self):
        manifest = self.full_manifest()
        draw.validate_manifest(manifest, self.root, production=False)
        manifest["sourceAssets"][0]["cells"][0]["targetPanelId"] = "missing"
        with self.assertRaisesRegex(ValueError, "must reference a draw-on region"):
            draw.validate_manifest(manifest, self.root, production=False)
        manifest = self.full_manifest()
        manifest["sourceAssets"][0]["cells"][0]["semanticObjectId"] = "wrong-object"
        with self.assertRaisesRegex(ValueError, "semanticObjectId must match"):
            draw.validate_manifest(manifest, self.root, production=False)
        manifest = self.full_manifest()
        manifest["sourceAssets"][0]["cells"][1]["targetRegionId"] = "region-0"
        with self.assertRaisesRegex(ValueError, "mapped more than once"):
            draw.validate_manifest(manifest, self.root, production=False)

    def test_manifest_rejects_raw_grid_as_draw_on_source(self):
        manifest = self.full_manifest()
        asset_file = manifest["sourceAssets"][0]["file"]
        manifest["comicPanels"][0]["file"] = asset_file
        with self.assertRaisesRegex(ValueError, "grid cannot be used directly as a draw-on panel"):
            draw.validate_manifest(manifest, self.root, production=False)
        manifest = self.full_manifest()
        region = manifest["comicPanels"][0]["drawPlan"]["regions"][0]
        region["sourceFile"] = asset_file
        region["inkMaskFile"] = manifest["sourceAssets"][0]["cells"][0]["contentMaskFile"]
        with self.assertRaisesRegex(ValueError, "grid cannot be used directly as sourceFile"):
            draw.validate_manifest(manifest, self.root, production=False)


if __name__ == "__main__":
    unittest.main()
