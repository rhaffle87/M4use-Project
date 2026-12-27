"""Studio Product Visualization Renderer for OpenSource-Mouse V2 (Split-Arc Nocturne).

Opens `OpenSource-Mouse/v2/CAD/mouse_v2_master.sc` (or a clean temp copy if locked)
via official SolidCraft MCP client (CPU raytracer) and renders 8 high-resolution PBR
studio product visualizations directly from actual CAD geometry into `v2/Renders/`:
  01_front_perspective.png        - Hero 3/4 front-left Split-Arc Nocturne studio perspective
  02_top_view.png                 - Overhead plan view proving strict bilateral X=0 symmetry
  03_side_view.png                - Left flank elevation: sculpted side caps, flank diffuser & 4 mm dark break
  04_bottom_view.png              - Underside view: 6x PTFE skates, sensor aperture, SW_MODE slot, 4 exposed screws
  05_exploded_assembly.png        - Full vertical/lateral exploded mechanical assembly (all 12 components)
  06_internal_layout.png          - Open-top internal T-wing PCB, MDBT50Q RF, mirrored side PCBs, elevated wheel & LiPo bay
  07_sensor_and_scroll_detail.png - Macro closeup of elevated Ø20 wheel, carrier cradle, encoder, DPI/sensor, RF & USB-C
  08_mounting_details.png         - Open-clamshell interior view of lower chassis (Z=4.965 standoffs) & upper shell (M2 bosses/baffles)
"""

from __future__ import annotations

import argparse
import math
import sys
import time
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
CAD_DIR = SCRIPT_DIR.parent
V2_DIR = CAD_DIR.parent
RENDERS_DIR = V2_DIR / "Renders"
BRAIN_DIR = Path(r"C:\Users\Rafli Alif\.gemini\antigravity\brain\c6a982fa-1173-4f57-aa97-d796d4911180")
MASTER_SC = CAD_DIR / "mouse_v2_master.sc"
LOCK_FILE = CAD_DIR / ".~mouse_v2_master.sc.lock"

ALL_OCCURRENCES = (
    "Lower_Chassis:1",
    "Upper_Shell:1",
    "Main_Buttons:1",
    "Side_Buttons_L:1",
    "Side_Buttons_R:1",
    "DPI_Button:1",
    "Diffusers:1",
    "Scroll_Wheel_Asm:1",
    "Scroll_Cradle_Asm:1",
    "Electronics_PCB:1",
    "Battery_Keepout:1",
    "PTFE_Skates:1",
)

sys.path.insert(0, str(SCRIPT_DIR))
from mcp_client import SolidCraftMCPClient  # noqa: E402


def get_readable_master_sc() -> Path:
    if LOCK_FILE.exists():
        tmp_copy = SCRIPT_DIR / "_render_v2_copy.sc"
        tmp_copy.write_bytes(MASTER_SC.read_bytes())
        print(f"  [INFO] Detected desktop lock {LOCK_FILE.name}; rendering from temp copy {tmp_copy.name}")
        return tmp_copy
    return MASTER_SC


def unlock_joints(client: SolidCraftMCPClient) -> None:
    jlist = client.call_command("joint.list", {})
    for j in jlist.get("joints", []):
        jname = j.get("name") or j.get("id")
        if jname:
            try:
                client.call_command("joint.delete", {"joint": jname})
            except Exception:
                pass


def render_raytrace(
    client: SolidCraftMCPClient,
    out_path: Path,
    camera: dict[str, Any],
    width: int = 1024,
    height: int = 768,
    samples: int = 1,
    exposure_ev: float = 0.55,
    copy_to_brain: bool = True,
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    client.call_command("render.output.size", {"width": width, "height": height})
    client.call_command("render.camera.set", {"camera": camera})

    attempt_spp = 1
    t0 = time.time()
    for attempt_spp in ([samples, 1] if samples > 1 else [1]):
        t0 = time.time()
        r = client.call_command(
            "render.start",
            {
                "integrator": "raytrace",
                "raytrace": {
                    "primary_samples": attempt_spp,
                    "denoise": True,
                    "exposure_ev": exposure_ev,
                },
            },
        )
        job = r.get("job") if isinstance(r, dict) else None
        for _ in range(600):
            st = client.call_command("render.status", {})
            q = st.get("queue", {}) if isinstance(st, dict) else {}
            if q.get("running", 0) == 0 and q.get("waiting", 0) == 0:
                if q.get("error"):
                    raise RuntimeError(f"Raytrace render error on {out_path.name}: {q['error']}")
                break
            time.sleep(0.25)

        exp_args: dict[str, Any] = {"path": str(out_path), "overwrite": True}
        if job:
            exp_args["job"] = job
        try:
            client.call_command("render.export", exp_args)
            break
        except Exception as exc:
            if "LimitExceeded" in str(exc) and attempt_spp > 1:
                print(f"  [RETRY] {out_path.name} exceeded raytrace work budget at {attempt_spp} spp; retrying at 1 spp...")
                continue
            raise

    dt = time.time() - t0
    sz = out_path.stat().st_size if out_path.exists() else 0
    if sz == 0:
        raise RuntimeError(f"Render export produced empty file: {out_path}")
    print(f"  [RENDER] {out_path.name} ({width}x{height}, {attempt_spp} spp) -> {sz:,} bytes in {dt:.1f}s")

    if copy_to_brain:
        BRAIN_DIR.mkdir(parents=True, exist_ok=True)
        (BRAIN_DIR / f"v2_{out_path.name}").write_bytes(out_path.read_bytes())


def render_standard_views(src_sc: Path, selected: set[str]) -> None:
    if selected & {"01", "02", "03"}:
        print("\n[RENDERS 01-03] Rendering assembled Split-Arc Nocturne exterior views...")
        with SolidCraftMCPClient(headless=True, in_file=str(src_sc)) as c:
            if "01" in selected:
                render_raytrace(
                    c,
                    RENDERS_DIR / "01_front_perspective.png",
                    camera={"target": [0.0, 2.0, 18.0], "distance": 186.0, "yaw": 2.25, "pitch": 0.40, "fov": 0.58},
                    samples=4,
                    exposure_ev=0.55,
                )
            if "02" in selected:
                render_raytrace(
                    c,
                    RENDERS_DIR / "02_top_view.png",
                    camera={"target": [0.0, 0.0, 20.0], "distance": 218.0, "yaw": -math.pi / 2, "pitch": 1.54, "fov": 0.45},
                    samples=1,
                    exposure_ev=0.58,
                )
            if "03" in selected:
                render_raytrace(
                    c,
                    RENDERS_DIR / "03_side_view.png",
                    camera={"target": [0.0, 0.0, 19.0], "distance": 240.0, "yaw": math.pi / 2, "pitch": 0.06, "fov": 0.45},
                    samples=1,
                    exposure_ev=0.58,
                )

    if "04" in selected:
        print("\n[RENDER 04] Rendering bottom underside view (flipped 180 deg under studio top-light)...")
        with SolidCraftMCPClient(headless=True, in_file=str(src_sc)) as c:
            unlock_joints(c)
            for occ in ALL_OCCURRENCES:
                c.call_command(
                    "occurrence.move",
                    {"occurrence": occ, "axis": [0.0, 1.0, 0.0], "angle": 180.0, "origin": [0.0, 0.0, 20.0], "move_grounded": True},
                )
            # Slightly brighten matte underside so skate pockets, SW_MODE slot & countersinks read crisply
            c.call_command(
                "appearance.assign",
                {
                    "bodies": ["lower_chassis"],
                    "color": "#2b303a",
                    "opacity": 1.0,
                    "pbr": {"metallic": 0.05, "roughness": 0.42, "dielectric_ior": 1.5},
                },
            )
            render_raytrace(
                c,
                RENDERS_DIR / "04_bottom_view.png",
                camera={"target": [0.0, 0.0, 39.5], "distance": 218.0, "yaw": -math.pi / 2, "pitch": 1.54, "fov": 0.45},
                samples=1,
                exposure_ev=0.58,
            )


def render_exploded_view(src_sc: Path, selected: set[str]) -> None:
    if "05" not in selected:
        return
    print("\n[RENDER 05] Rendering V2 12-component exploded assembly...")
    with SolidCraftMCPClient(headless=True, in_file=str(src_sc)) as c:
        moves = [
            {"occurrence": "PTFE_Skates:1", "translate": [0.0, 0.0, -18.0]},
            {"occurrence": "Electronics_PCB:1", "translate": [0.0, 0.0, 18.0]},
            {"occurrence": "Battery_Keepout:1", "translate": [0.0, -8.0, 30.0]},
            {"occurrence": "Scroll_Cradle_Asm:1", "translate": [14.0, 4.0, 34.0]},
            {"occurrence": "Scroll_Wheel_Asm:1", "translate": [0.0, 6.0, 46.0]},
            {"occurrence": "Diffusers:1", "translate": [0.0, 0.0, 56.0]},
            {"occurrence": "Upper_Shell:1", "translate": [0.0, 0.0, 68.0]},
            {"occurrence": "Side_Buttons_L:1", "translate": [-24.0, 0.0, 68.0]},
            {"occurrence": "Side_Buttons_R:1", "translate": [24.0, 0.0, 68.0]},
            {"occurrence": "DPI_Button:1", "translate": [0.0, -2.0, 92.0]},
            {"occurrence": "Main_Buttons:1", "translate": [0.0, 6.0, 96.0]},
        ]
        try:
            c.call_command("explode.create", {"name": "Exploded_Studio_V2", "moves": moves})
            c.call_command("explode.show", {"view": "Exploded_Studio_V2"})
        except Exception as exc:
            print(f"  Note: explode.create fallback ({exc}); applying direct occurrence transforms in-memory...")
            unlock_joints(c)
            for mv in moves:
                c.call_command("occurrence.move", {"occurrence": mv["occurrence"], "translate": mv["translate"]})

        render_raytrace(
            c,
            RENDERS_DIR / "05_exploded_assembly.png",
            camera={"target": [0.0, 2.0, 44.0], "distance": 360.0, "yaw": 2.30, "pitch": 0.34, "fov": 0.56},
            samples=1,
            exposure_ev=0.58,
        )


def render_internal_and_detail_views(src_sc: Path, selected: set[str]) -> None:
    if "06" in selected:
        print("\n[RENDER 06] Rendering V2 internal layout (T-wing PCB, RF, mirrored side PCBs, elevated wheel & LiPo)...")
        with SolidCraftMCPClient(headless=True, in_file=str(src_sc)) as c:
            unlock_joints(c)
            c.batch(
                [
                    {"command": "occurrence.move", "params": {"occurrence": occ, "translate": [0.0, 0.0, 600.0]}}
                    for occ in ("Upper_Shell:1", "Main_Buttons:1", "DPI_Button:1", "Diffusers:1")
                ],
                report=False,
            )
            render_raytrace(
                c,
                RENDERS_DIR / "06_internal_layout.png",
                camera={"target": [0.0, 4.0, 16.0], "distance": 176.0, "yaw": 2.25, "pitch": 0.58, "fov": 0.55},
                samples=1,
                exposure_ev=0.58,
            )

    if "07" in selected:
        print("\n[RENDER 07] Rendering sensor, RF, and elevated scroll wheel detail...")
        with SolidCraftMCPClient(headless=True, in_file=str(src_sc)) as c:
            unlock_joints(c)
            c.batch(
                [
                    {"command": "occurrence.move", "params": {"occurrence": occ, "translate": [0.0, 0.0, 600.0]}}
                    for occ in ("Upper_Shell:1", "Main_Buttons:1", "DPI_Button:1", "Diffusers:1", "Side_Buttons_L:1", "Side_Buttons_R:1")
                ],
                report=False,
            )
            render_raytrace(
                c,
                RENDERS_DIR / "07_sensor_and_scroll_detail.png",
                camera={"target": [2.0, 24.0, 17.0], "distance": 115.0, "yaw": 0.80, "pitch": 0.52, "fov": 0.52},
                samples=1,
                exposure_ev=0.58,
            )

    if "08" in selected:
        print("\n[RENDER 08] Rendering open-clamshell interior mounting details...")
        with SolidCraftMCPClient(headless=True, in_file=str(src_sc)) as c:
            unlock_joints(c)
            hide = (
                "Electronics_PCB:1", "Battery_Keepout:1", "Scroll_Wheel_Asm:1", "Scroll_Cradle_Asm:1",
                "Main_Buttons:1", "Side_Buttons_L:1", "Side_Buttons_R:1", "DPI_Button:1", "Diffusers:1", "PTFE_Skates:1",
            )
            c.batch(
                [{"command": "occurrence.move", "params": {"occurrence": occ, "translate": [0.0, 0.0, 600.0]}} for occ in hide],
                report=False,
            )
            c.call_command(
                "occurrence.move",
                {"occurrence": "Upper_Shell:1", "axis": [0.0, 1.0, 0.0], "angle": 180.0, "origin": [0.0, 0.0, 20.0]},
            )
            c.call_command(
                "occurrence.move",
                {"occurrence": "Upper_Shell:1", "translate": [76.0, 0.0, 2.0]},
            )
            c.batch(
                [
                    {
                        "command": "appearance.assign",
                        "params": {
                            "bodies": ["lower_chassis"],
                            "color": "#343b47",
                            "opacity": 1.0,
                            "pbr": {"metallic": 0.05, "roughness": 0.42, "dielectric_ior": 1.5},
                        },
                    },
                    {
                        "command": "appearance.assign",
                        "params": {
                            "bodies": ["upper_shell"],
                            "color": "#3d4654",
                            "opacity": 1.0,
                            "pbr": {"metallic": 0.05, "roughness": 0.42, "dielectric_ior": 1.5},
                        },
                    },
                ],
                report=False,
            )
            render_raytrace(
                c,
                RENDERS_DIR / "08_mounting_details.png",
                camera={"target": [38.0, 0.0, 14.0], "distance": 248.0, "yaw": 0.0, "pitch": 0.92, "fov": 0.54},
                samples=1,
                exposure_ev=0.58,
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Render V2 Split-Arc Nocturne studio views")
    parser.add_argument("--views", default="01,02,03,04,05,06,07,08", help="Comma-separated view IDs (01..08)")
    args = parser.parse_args()
    selected = {v.strip().zfill(2) for v in args.views.split(",") if v.strip()}

    if not MASTER_SC.exists():
        raise FileNotFoundError(f"Missing {MASTER_SC}; run build_mouse_v2.py first.")
    t0 = time.time()
    src_sc = get_readable_master_sc()
    render_standard_views(src_sc, selected)
    render_exploded_view(src_sc, selected)
    render_internal_and_detail_views(src_sc, selected)
    tmp_copy = SCRIPT_DIR / "_render_v2_copy.sc"
    if tmp_copy.exists():
        tmp_copy.unlink()
    print(f"\n[DONE] Rendered views {sorted(selected)} into {RENDERS_DIR} in {time.time() - t0:.1f}s!")


if __name__ == "__main__":
    main()
