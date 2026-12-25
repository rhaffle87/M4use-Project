"""Studio Product Visualization Renderer for OpenSource-Mouse using SolidCraft CPU Raytracer.

Opens `OpenSource-Mouse/CAD/mouse_master.sc` (or a clean temp copy if locked by desktop app)
via official SolidCraft MCP client and renders 8 high-resolution PBR raytraced studio product
visualizations directly from the actual CAD geometry into `OpenSource-Mouse/Renders/`:
  01_front_perspective.png       - Hero 3/4 front-left studio perspective
  02_top_view.png                - Overhead ergonomic plan view
  03_side_view.png               - Left-thumb profile elevation showing palm hump & contoured side buttons
  04_bottom_view.png             - Underside view showing 6x PTFE skates, sensor aperture & 4x countersunk screws
  05_exploded_assembly.png       - Full vertical/lateral exploded mechanical assembly
  06_internal_layout.png         - Open-top internal electronics, switches, wheel, side sub-PCB & battery keep-out layout
  07_sensor_and_scroll_detail.png- Macro closeup of scroll wheel, encoder, cradle, middle switch, L-switch stem & USB-C
  08_mounting_details.png        - Open-clamshell interior view of lower chassis ribs/towers & upper shell M2 bosses
"""

from __future__ import annotations

import math
import sys
import time
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
CAD_DIR = SCRIPT_DIR.parent
PROJECT_DIR = CAD_DIR.parent
RENDERS_DIR = PROJECT_DIR / "Renders"
BRAIN_DIR = Path(r"C:\Users\Rafli Alif\.gemini\antigravity\brain\c6a982fa-1173-4f57-aa97-d796d4911180")
MASTER_SC = CAD_DIR / "mouse_master.sc"
LOCK_FILE = CAD_DIR / ".~mouse_master.sc.lock"

sys.path.insert(0, str(SCRIPT_DIR))
from mcp_client import SolidCraftMCPClient  # noqa: E402


def get_readable_master_sc() -> Path:
    """Return MASTER_SC or a clean temp copy in CAD/scripts if desktop app holds a lock file."""
    if LOCK_FILE.exists():
        tmp_copy = CAD_DIR / "scripts" / "_render_copy.sc"
        tmp_copy.write_bytes(MASTER_SC.read_bytes())
        print(f"  [INFO] Detected desktop lock {LOCK_FILE.name}; rendering from temp copy {tmp_copy.name}")
        return tmp_copy
    return MASTER_SC


def prepare_raytrace_materials(client: SolidCraftMCPClient) -> None:
    """SolidCraft cpu-raytrace requires opacity=1.0 on all bodies; upgrade translucent parts to crisp glossy PBR."""
    client.batch(
        [
            {
                "command": "appearance.assign",
                "params": {
                    "bodies": ["lens_lm19_lsi"],
                    "color": "#74bfe8",
                    "opacity": 1.0,
                    "pbr": {"metallic": 0.15, "roughness": 0.10, "dielectric_ior": 1.52},
                },
            },
            {
                "command": "appearance.assign",
                "params": {
                    "bodies": ["battery_keepout"],
                    "color": "#2b86e3",
                    "opacity": 1.0,
                    "pbr": {"metallic": 0.20, "roughness": 0.38, "dielectric_ior": 1.50},
                },
            },
        ],
        report=False,
    )


def unlock_joints(client: SolidCraftMCPClient) -> None:
    """Remove joints in memory (never saved) to stage exploded/detail/clamshell studio poses."""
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
    exposure_ev: float = 0.50,
    copy_to_brain: bool = False,
) -> None:
    """Configure camera, run SolidCraft built-in CPU raytracer with denoise, and export PNG."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    client.call_command("render.output.size", {"width": width, "height": height})
    client.call_command("render.camera.set", {"camera": camera})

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
        (BRAIN_DIR / out_path.name).write_bytes(out_path.read_bytes())


def render_standard_views(src_sc: Path) -> None:
    """Render views 01..04 from pristine assembled mouse_master.sc."""
    print("\n[RENDERS 01-04] Rendering assembled studio exterior views...")
    with SolidCraftMCPClient(headless=True, in_file=str(src_sc)) as c:
        prepare_raytrace_materials(c)
        # 01: Hero 3/4 Front-Left Perspective (keep freshly rendered 4 spp hero if already present)
        p01 = RENDERS_DIR / "01_front_perspective.png"
        if not (p01.exists() and p01.stat().st_size > 100_000):
            render_raytrace(
                c,
                p01,
                camera={"target": [0.0, 2.0, 17.0], "distance": 182.0, "yaw": 2.25, "pitch": 0.40, "fov": 0.58},
                samples=4,
                exposure_ev=0.50,
                copy_to_brain=True,
            )
        else:
            print(f"  [KEEP] {p01.name} already rendered ({p01.stat().st_size:,} bytes)")
        # 02: Overhead Top Plan View (generous studio margin around full 122x66 silhouette!)
        render_raytrace(
            c,
            RENDERS_DIR / "02_top_view.png",
            camera={"target": [0.0, 0.0, 20.0], "distance": 215.0, "yaw": -math.pi / 2, "pitch": 1.54, "fov": 0.45},
            samples=1,
            exposure_ev=0.55,
            copy_to_brain=True,
        )
        # 03: True Left-Side Thumb Profile Elevation (yaw=+pi/2 looks straight at -X thumb wall!)
        render_raytrace(
            c,
            RENDERS_DIR / "03_side_view.png",
            camera={"target": [0.0, 0.0, 19.0], "distance": 210.0, "yaw": math.pi / 2, "pitch": 0.06, "fov": 0.45},
            samples=1,
            exposure_ev=0.55,
            copy_to_brain=True,
        )

    # 04: Underside Bottom View — flip entire mouse 180° around Y under bright studio top-light!
    with SolidCraftMCPClient(headless=True, in_file=str(src_sc)) as c:
        prepare_raytrace_materials(c)
        unlock_joints(c)
        for occ in (
            "Lower_Chassis:1", "Upper_Shell:1", "Main_Buttons:1", "Side_Buttons:1",
            "Scroll_Wheel_Asm:1", "Scroll_Cradle_Asm:1", "Electronics_PCB:1", "PTFE_Skates:1",
        ):
            c.call_command(
                "occurrence.move",
                {"occurrence": occ, "axis": [0.0, 1.0, 0.0], "angle": 180.0, "origin": [0.0, 0.0, 20.0], "move_grounded": True},
            )
        # Slightly lighten matte black base underside so countersinks & skate pockets pop crisply under studio light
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
            camera={"target": [0.0, 0.0, 39.5], "distance": 215.0, "yaw": -math.pi / 2, "pitch": 1.54, "fov": 0.45},
            samples=1,
            exposure_ev=0.55,
            copy_to_brain=True,
        )


def render_exploded_view(src_sc: Path) -> None:
    """Render 05_exploded_assembly.png using vertical/lateral component separation."""
    print("\n[RENDER 05] Rendering exploded assembly...")
    with SolidCraftMCPClient(headless=True, in_file=str(src_sc)) as c:
        prepare_raytrace_materials(c)
        moves = [
            {"occurrence": "PTFE_Skates:1", "translate": [0.0, 0.0, -20.0]},
            {"occurrence": "Electronics_PCB:1", "translate": [0.0, 0.0, 20.0]},
            {"occurrence": "Scroll_Cradle_Asm:1", "translate": [14.0, 0.0, 34.0]},
            {"occurrence": "Scroll_Wheel_Asm:1", "translate": [0.0, 0.0, 44.0]},
            {"occurrence": "Upper_Shell:1", "translate": [0.0, 0.0, 62.0]},
            {"occurrence": "Side_Buttons:1", "translate": [-24.0, 0.0, 62.0]},
            {"occurrence": "Main_Buttons:1", "translate": [0.0, 4.0, 88.0]},
        ]
        try:
            c.call_command("explode.create", {"name": "Exploded_Studio", "moves": moves})
            c.call_command("explode.show", {"view": "Exploded_Studio"})
        except Exception as exc:
            print(f"  Note: explode.create fallback ({exc}); applying direct occurrence transforms in-memory...")
            unlock_joints(c)
            for mv in moves:
                c.call_command("occurrence.move", {"occurrence": mv["occurrence"], "translate": mv["translate"]})

        render_raytrace(
            c,
            RENDERS_DIR / "05_exploded_assembly.png",
            camera={"target": [-2.0, 2.0, 42.0], "distance": 340.0, "yaw": 2.30, "pitch": 0.34, "fov": 0.56},
            samples=1,
            exposure_ev=0.55,
            copy_to_brain=True,
        )


def render_internal_and_detail_views(src_sc: Path) -> None:
    """Render 06_internal_layout.png, 07_sensor_and_scroll_detail.png, and 08_mounting_details.png."""
    print("\n[RENDERS 06-08] Rendering internal layout, sensor/scroll macro, and open-clamshell mounting details...")

    # 06: Keep freshly rendered 06_internal_layout.png if present (>100 KB)
    p06 = RENDERS_DIR / "06_internal_layout.png"
    if not (p06.exists() and p06.stat().st_size > 100_000):
        with SolidCraftMCPClient(headless=True, in_file=str(src_sc)) as c:
            prepare_raytrace_materials(c)
            unlock_joints(c)
            c.batch(
                [
                    {"command": "occurrence.move", "params": {"occurrence": "Upper_Shell:1", "translate": [0.0, 0.0, 600.0]}},
                    {"command": "occurrence.move", "params": {"occurrence": "Main_Buttons:1", "translate": [0.0, 0.0, 600.0]}},
                ],
                report=False,
            )
            render_raytrace(
                c,
                p06,
                camera={"target": [-2.0, 4.0, 14.0], "distance": 170.0, "yaw": 2.25, "pitch": 0.58, "fov": 0.55},
                samples=1,
                exposure_ev=0.55,
                copy_to_brain=True,
            )
    else:
        print(f"  [KEEP] {p06.name} already rendered ({p06.stat().st_size:,} bytes)")

    # 07: Keep freshly rendered 07_sensor_and_scroll_detail.png if present (>100 KB)
    p07 = RENDERS_DIR / "07_sensor_and_scroll_detail.png"
    if not (p07.exists() and p07.stat().st_size > 100_000):
        with SolidCraftMCPClient(headless=True, in_file=str(src_sc)) as c:
            prepare_raytrace_materials(c)
            unlock_joints(c)
            c.batch(
                [
                    {"command": "occurrence.move", "params": {"occurrence": "Upper_Shell:1", "translate": [0.0, 0.0, 600.0]}},
                    {"command": "occurrence.move", "params": {"occurrence": "Main_Buttons:1", "translate": [0.0, 0.0, 600.0]}},
                    {"command": "occurrence.move", "params": {"occurrence": "Side_Buttons:1", "translate": [0.0, 0.0, 600.0]}},
                ],
                report=False,
            )
            render_raytrace(
                c,
                p07,
                camera={"target": [1.0, 24.0, 14.0], "distance": 108.0, "yaw": 0.85, "pitch": 0.52, "fov": 0.52},
                samples=1,
                exposure_ev=0.55,
            )
    else:
        print(f"  [KEEP] {p07.name} already rendered ({p07.stat().st_size:,} bytes)")

    # 08: Mounting Details — Open-Clamshell Interior View (Lower Chassis upright left, Upper Shell inverted right)
    with SolidCraftMCPClient(headless=True, in_file=str(src_sc)) as c:
        prepare_raytrace_materials(c)
        unlock_joints(c)
        for occ in ("Electronics_PCB:1", "Scroll_Wheel_Asm:1", "Scroll_Cradle_Asm:1", "Main_Buttons:1", "Side_Buttons:1", "PTFE_Skates:1"):
            c.call_command("occurrence.move", {"occurrence": occ, "translate": [0.0, 0.0, 600.0]})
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
            camera={"target": [38.0, 0.0, 14.0], "distance": 245.0, "yaw": 0.0, "pitch": 0.92, "fov": 0.54},
            samples=1,
            exposure_ev=0.58,
            copy_to_brain=True,
        )


def main() -> None:
    if not MASTER_SC.exists():
        raise FileNotFoundError(f"Missing {MASTER_SC}; run build_mouse.py first.")
    t0 = time.time()
    src_sc = get_readable_master_sc()
    render_standard_views(src_sc)
    render_exploded_view(src_sc)
    render_internal_and_detail_views(src_sc)
    # Clean up temp copy if created
    tmp_copy = CAD_DIR / "scripts" / "_render_copy.sc"
    if tmp_copy.exists():
        tmp_copy.unlink()
    print(f"\n[DONE] All 8 studio product renders exported to {RENDERS_DIR} in {time.time() - t0:.1f}s!")


if __name__ == "__main__":
    main()
