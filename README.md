# Campo

The camera list behind the Campo app: a list of UK speed and red light cameras and average speed zones, rebuilt every Monday.

- `cameras-uk.json`: the list
- `version.json`: its date, size and checksum
- `roads/`: builds a map of UK roads and their speed limits each month, published under [Releases](https://github.com/Imisibamiro/campo/releases/tag/roads)

The job stops without publishing if the new list looks wrong, for example if many cameras vanish at once.

Cameras marked `possible` come only from an older source and may have been removed. Mobile vans aren't included. Always follow road signs.

## Licence and credits

The list is available under the [Open Database Licence 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0
- [MapAtlas](https://mapatlas.eu) Camera Index, May 2024 snapshot, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), trimmed and merged
