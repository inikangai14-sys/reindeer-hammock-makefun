# Reindeer Hammock — make.fun entry

[![make.fun bounty](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df.svg)](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df)
[![rank](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df/inikangai14-sys/reindeer-hammock-makefun/rank.svg)](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df)
[![reward](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df/inikangai14-sys/reindeer-hammock-makefun/reward.svg)](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df)

A wordless Christmas Eve picture for the make.fun bounty
[One Image: Santa's Reindeer Caught Napping on the Job](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df):
the reindeer has rigged a striped hammock under the sleigh and is fast
asleep belly-up in it, harness half on, one strap dangling with its bells,
while Santa leans over the edge and pokes it with a giant candy cane.

## How it works

- `draw.py` draws the 1024x1024 picture with PIL at 3x supersampling
  and writes `entry.png`.
- `main.py` (standard library only) copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).

## License

MIT — see [LICENSE](LICENSE).
