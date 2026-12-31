# Orchard

A block planner for an orchard: drag the spacing handles on a drawn plan and it returns how many trees fit, how much ground the canopies cover, the crop band that follows, and the day the season reaches harvest.

![Orchard](card-en.jpg)

## What it does

You describe a block by dragging two handles on a scale drawing. The left handle sets the space between rows, the top handle sets the space between trees in a row. From those two numbers and the block's size it returns:

- how many whole trees fit, as rows and trees per row
- trees per hectare
- what share of the ground the mature canopies cover
- a crop band in kilograms, from a low and a high yield per tree that you set
- the harvest day, from accumulated growing degree days over a bundled example season

Everything is arithmetic you can check by hand. There is no trained model and nothing is estimated at run time beyond the formulas.

## How to run it

```
python app.py
```

Open http://localhost:8200. Set `PORT` to move it. Python standard library only, no packages, no build step.

```
python -m unittest test_orchard
```

runs the nine tests.

## How it works

**The grid.** A rectangular planting is rows across the block's width and trees along its length: `rows = floor(width / row spacing)`, `trees per row = floor(length / tree spacing)`. Part rows are not counted, because half a tree is not a tree. Trees per hectare is `10000 / (row spacing × tree spacing)`, which is how extension services quote planting density.

**Canopy cover.** `trees × π × radius² / area`, capped at 1. It answers "will the block close its rows", not "how much light reaches the floor".

**Growing degree days.** For each day, `max(0, mean temperature − base temperature)`, summed over the season. The harvest window is the first day the running total crosses the target you set.

`orchard.py` holds all of it, `app.py` is the HTTP shell, and the page is `index.html`, `style.css` and `app.js`.

## Measured result

Nine tests, all passing, on the arithmetic:

| Check | Result |
| --- | --- |
| Trees per hectare at 6 × 4 m | 416.67, matches 10000/24 |
| Whole trees in 60 × 80 m at 6 × 4 m | 10 rows of 20, 200 trees |
| A 65 m width at 6 m spacing | 10 rows, the leftover 5 m dropped |
| Canopy cover with over-sized canopies | capped at 1.0 |
| Degree days with days below the base | those days contribute 0 |
| Harvest crossing | first day at or above the target, not the nearest |
| Example season | 1,609.1 GDD above 10 °C, harvest at day 214 |

The page and the tests agree: the block above returns 200 trees, 416.7 trees per hectare, 42% canopy cover, 4,000 to 7,000 kg and day 214.

## Limitations

- The yield per tree is an input, not a prediction. The defaults (20 to 35 kg) are example figures to show the shape of the output, not a recommendation for any variety or region.
- The season is a bundled example series, a smooth warm-up with a weekly wobble. It is not a weather record; the harvest day means "under these temperatures", and a real answer needs the block's own daily means.
- A rectangular grid only. No offset or hexagonal planting, no missing trees, no replant gaps.
- Canopy cover treats every tree as a circle of the same radius. It ignores overlap between neighbours, so it saturates early on tight spacings.
- Degree days use a single base temperature and a simple mean; no upper cut-off, no chill hours, no variety-specific heat requirement.
- Nothing is saved. The block resets on reload.

## If someone asks about it in an interview

**What is this?** A planner for an orchard block. You set the spacing by dragging on a scale drawing and it tells you the tree count, the ground cover, the crop band and when the season reaches harvest.

**Why not a machine learning model?** Because the question is arithmetic, and a model would hide it. Trees per hectare is a division. Degree days are a sum. A model here would need years of harvest records to say something less certain than the formula, and you could not check it on the back of an envelope.

**What did you actually verify?** Nine tests on the maths: the grid drops part rows, the density matches the standard formula, canopy cover caps at one, days below the base temperature contribute nothing, and the harvest day is the first crossing rather than the closest. The page and the tests return the same numbers for the same block.

**What are the weak points?** The yield figure is an assumption the user supplies, not a prediction, and the season is an example rather than a station record. Both are labelled on the page. The geometry is a plain rectangle, so it does not model a real block with gaps and a headland.

**What would you do next?** Read a station's daily temperatures instead of the example season, add an upper temperature cut-off to the degree-day sum, and support offset planting, which is what most new orchards actually use.

## Files

```
orchard.py        the arithmetic: grid, density, canopy, yield band, degree days
app.py            HTTP server and the JSON endpoint
index.html        the page
style.css         its styling
app.js            the drawing, the two drag handles, the live figures
Amiri-Regular.ttf the embedded Arabic and Latin typeface
test_orchard.py   nine tests on the arithmetic
demo.mp4          screen recording of the page running
card-en.jpg       the card image
```
