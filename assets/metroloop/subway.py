import json
from pathlib import Path
from physbooth import PhysBooth, SceneCatalog

plan = json.loads(Path(__file__).with_suffix(".json").read_text())
shot = SceneCatalog().shot_presets("subway_platform")["farewell"]
with PhysBooth.from_preset(shot, device="gpu", **plan["setup"]) as env:
    env.reset()
    p = env.planner
    p.apply(plan["frame"])
    view = p.step(plan["light"])
    view.image.save("auto.jpg", quality=94)

    # Keep XBot still and let the train blur.
    if view.camera["shutter_seconds"] < 1/60:
        p.camera.set_mode("M")
        p.camera.set_iso(100)
        p.camera.set_aperture(2.2)
        p.camera.set_shutter_speed("1/8")
    p.shoot().image.save("subway.jpg", quality=94)
