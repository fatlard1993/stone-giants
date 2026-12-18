# Stone Giants

<a href="https://fatlard1993.github.io/ender-index/mod/github/fatlard1993/stone-giants"><img src="https://fatlard1993.github.io/ender-index/badge.svg" alt="Get it on ender index"></a>

Giants of living stone, asleep in the mountains. Asleep, a giant looks like any other outcrop of the rock around it, with a bit of ore showing on its front. Start mining it and it stands up.

![A mossy stone giant standing in a meadow beside another still asleep as a mossy outcrop, a diamond ore showing on its front](screenshots/stone-giant-waking.jpg)

The high country has goats, the odd stray, and nothing that makes you think twice before you dig into a hillside. This puts something up there that is worth thinking twice about: rocks that are not rocks, and do not like being mined.

## The giants

Each kind of country has its own giant: made of its own rock, built its own way, sleeping as its own shape of outcrop, and fighting its own way.

![The five kinds of stone giant standing in a row: mossy, crag, peak, shore and frost](screenshots/stone-giant-varieties.jpg)

- **Mossy Giant**, in meadows and windswept forests: it brawls.
- **Crag Giant**, in windswept hills and windswept gravelly hills: it throws rock.
- **Peak Giant**, on stony peaks: it stamps.
- **Shore Giant**, on stony shores: it shoves, often into the sea.
- **Frost Giant**, on frozen peaks, jagged peaks, snowy slopes and groves: it throws ice that freezes and slows what it hits.

## Meeting one

- A sleeping giant is an outcrop of the rock it is made of, with **one ore showing low on its front**, always diamond or emerald. That ore is the bait.
- **The first swing of a tool at any of its stones wakes it**, and digging near one can wake it as well.
- A giant left a minute with nobody to fight, and with no player within sixteen blocks, lies down wherever it is and is an outcrop again, fully healed.
- Killed, it drops cobblestone, the ore block it was wearing, the diamond or emerald out of it, and some of its own stone.

## Learn more

- [The giants](docs/giants.md): each giant's country, size, build and way of fighting, its health and blows beside an iron golem's, and how their bodies and faces are made.
- [Finding, waking and killing a giant](docs/finding-and-waking.md): how many there are, each one's outcrop, what wakes one, how it goes back to sleep, and what it drops.

## For server owners

### Summoning

`/summon stone-giants-justfatlard:crag_giant` (or `mossy_giant`, `peak_giant`, `shore_giant`, `frost_giant`) brings one **awake**, and adding `{Asleep:true}` lays one down asleep.

### Pandorical

[Pandorical](https://github.com/fatlard1993/pandorical) is required on the server (the version this mod needs is in its `fabric.mod.json`), and on a player's client to see a giant as a giant; the mod will not load without it, or without [Fabric API](https://modrinth.com/mod/fabric-api), on the server.

**Asleep, a giant is real blocks**, so everybody sees the disguise, Pandorical or not. **Awake, without Pandorical client-side**, a player sees it as an iron golem at the giant's size, and it still hits like a giant; thrown rock and ice show as what they are to everybody.

### Development

Installing, the art pipeline and the tests are in [DEVELOPMENT.md](DEVELOPMENT.md).

### License

MIT, see [LICENSE](LICENSE).
