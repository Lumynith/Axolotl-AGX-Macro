One FOLDER of reference images per map (Raid uses the same maps as
Story), used by core/stage_select.py to find and click the
right card in the map carousel. Not the same folder as
Assets/map/<Category>/ (the Place Unit picker's full map preview
thumbnails) -- this one holds small name-label crops, keyed by exact map
name.

The FOLDER name MUST exactly match that map's `map` value on a Task card
(Task screen > Task Builder > Map), and every .png inside it is tried as
an interchangeable variant of that map's label (same one-folder-per-name
layout as Assets/ui -- see core.vision.template_variant_paths), e.g.:

  Xyrus Academy/Xyrus Academy.png
  City Z/City Z.png
  Kassen/Kassen.png
  Nazarick/Nazarick.png

The four Story map folders above still hold the OLD maps' labels -- capture
each new label once or the macro cannot pick that map.

If a map's label isn't being found on your setup, add another crop of it
to that map's folder (Settings > General > Image Manager > the "Map Names"
tab captures and saves one for you) instead of replacing the shipped one
-- the search tries every image in the folder.

Crop tightly around just the map's NAME LABEL (the bold white text under
the thumbnail art, e.g. "Nazarick") -- not the thumbnail art itself
and not the whole card. The search only looks inside a thin strip
(x0 y463 w1152 h30, the whole card row's label band) so the crop only
needs to cover that text, with a little margin. Matching is plain
whole-image (no background/transparency handling) -- crop it as an
ordinary rectangular screenshot, background included.

Use Settings > Debug > "Story Map Region" to capture exactly that search
band from the live game as a reference screenshot, if you want to check
what the crop should look like or verify your reference image lines up.
