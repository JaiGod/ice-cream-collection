# Ice Cream Collection

Fifty-nine ice creams modeled in Blender 5.3: cones, bowls, sundaes, bars, cups and gelato pans, each built from a reference photo.

**Website:** https://jaigod.github.io/ice-cream-collection/ (turn every model around in 3D and download it)

![All 59 models](renders/contact-sheet.jpg)

## What's here

| Path | Contents |
| --- | --- |
| `ice-cream-collection.blend` | The Blender scene, one collection per model, laid out on a grid |
| `models/` | 59 GLB exports, in metres, origin at the base of each model |
| `thumbs/` | 640 px transparent renders of each model (EEVEE) |
| `textures/` | Baked ripple and marble flavour maps |
| `icecream_lib.py` | Geometry library: scoops, soft serve, waffle cones, bowls, glasses, toppings |
| `icecream_models.py` | The 59 recipes and the build, export and render pipeline |
| `build_all.py` | Rebuilds everything headlessly |
| `manifest.json` | Name, description, dimensions and triangle count for each model |
| `index.html`, `site/`, `vendor/` | The website (three.js is vendored, nothing to install) |

## Rebuild

```
blender -b --factory-startup --python build_all.py
```

This regenerates the .blend, every GLB, the thumbnails and `manifest.json` in under a minute.

## How the models are made

- **Scoops** are spheres displaced with broad lumps, fine frost, parallel scooper drag marks and a ragged collar at the base. Each has its own seed.
- **Ripple and marble flavours** are baked from 3D noise into seamless textures, so the pattern wraps a scoop without a seam.
- **Soft serve** follows a star-nozzle rope coiled upward, with grooves that twist as it rises.
- **Waffle cones** have a pressed diamond grid, a rolled rim and darker browning in the grooves.
- **Scale** is real: a scoop is about 7 cm across, a cone about 10 cm tall, a sprinkle 8 mm long.

## Credits

Modeled by Jaineil Rana. three.js (MIT) powers the web viewer.
