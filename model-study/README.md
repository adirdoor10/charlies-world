# Charlie • portrait study

![Full-body view](Charlie.png)
![Expression study](Smile.png)

This is an editable, unrigged Blender 4.3 study. The game still uses its existing Charlie. The original game model is backed up here as `original.glb`.

To regenerate both views and the Blender scene, run this command in an empty output directory.

```sh
blender -b --factory-startup --python-exit-code 1 -P /path/to/model-study/portrait.py
```

Select **Tilt** to pose the whole head. Each coat section is a curve object parented to its underlying mesh. For mobile gameplay, simplify the fur, bake the surface detail and test the rig before exporting.
