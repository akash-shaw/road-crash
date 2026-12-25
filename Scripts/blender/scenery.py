"""Groups of the countryside scenery. The meshes are in foliage.py, farm.py, buildings.py and backdrop.py."""
import backdrop as d
import buildings as b
import farm as f
import foliage as p


def spec(*items):
    return lambda: [make() for make, _ in items], [limit for _, limit in items]


GROUPS = {
    "scenery": spec(
        (p.tree_oak, 520), (p.tree_round, 420), (p.tree_tall, 360), (p.tree_birch, 420), (p.tree_pine, 360), (p.tree_apple, 420), (p.bush, 200),
        (p.hedge, 160), (p.grass, 70), (p.flowers, 110), (p.sunflowers, 260), (p.wheat, 200), (p.reeds, 90),
        (f.rock, 100), (f.rocks, 220), (f.fence, 130), (f.wall, 220), (f.pole, 260), (f.post, 50), (f.sign, 150), (f.signpost, 160),
        (f.bale, 220), (f.haystack, 160), (f.scarecrow, 300), (f.cow, 420), (f.sheep, 260), (f.tractor, 700), (f.cart, 500), (f.lamp, 140)),
    "landmarks": spec(
        (b.barn, 800), (b.farmhouse, 800), (b.cottage, 500), (b.silo, 300), (b.windmill, 500), (b.blades, 250), (b.church, 700), (b.water_tower, 450),
        (d.pond, 220), (d.hills, 3000), (d.cloud, 350), (d.cloud_b, 350), (d.cloud_c, 350)),
}
