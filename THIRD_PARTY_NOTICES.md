# Third-party notices and asset provenance

The MIT licence covers original project materials to the extent rights are held by the maintainer. It does not relicense third-party components, trademarks or external services. RC9 is a source-only candidate: no runtime wheels, fonts, SDL DLLs, frozen executables or installers are bundled.

| Component | Role | Licence / upstream information |
|---|---|---|
| Python | Interpreter, separately installed | [PSF licence and notices](https://docs.python.org/3/license.html) |
| Pygame | Runtime | [LGPL 2.1 and notices](https://github.com/pygame/pygame/blob/main/docs/LGPL.txt) |
| NumPy | Runtime | [BSD-3-Clause and bundled notices](https://github.com/numpy/numpy/blob/main/LICENSE.txt) |
| SDL 2 | Pygame backend | [zlib licence](https://github.com/libsdl-org/SDL/blob/SDL2/LICENSE.txt) |
| Pillow | Optional offline previews | [HPND and related notices](https://github.com/python-pillow/Pillow/blob/main/LICENSE) |
| PyInstaller | Optional local build | [GPL with bootloader exception; some Apache-2.0 files](https://pyinstaller.org/en/stable/license.html) |
| Inno Setup | Optional local installer build | [Upstream licence](https://jrsoftware.org/files/is/license.txt) |

The actual dependency versions and their bundled libraries determine obligations. Before any binary redistribution, inventory the resolved components, include applicable full licence texts and notices, and meet any source, relinking or other obligations (including LGPL requirements). A PyInstaller exception does not remove dependency obligations. The source prerequisites are intentionally not vendored.

## Assets and authorship

The current game generates vehicle meshes, circuit geometry, scenery, markings and audio procedurally. The project includes an original WIRE GP icon, game-rendered PNG previews and source-generated technical SVGs. No commercial music, texture packs or model libraries are intentionally bundled. Fonts used at runtime or by preview tools come from the local software environment, not a distributed font file. Historic PNGs include earlier screenshots and offline render plates; their historic labels and credits are not current branding. New RC9 previews are staged actual drawing calls, not native SDL screenshots. The visual review is a screening step, not proof of asset rights; the maintainer must approve provenance before publication.

Google Gemini and OpenAI ChatGPT assisted development and documentation. They are tools, not copyright holders listed in LICENSE. No claim of exclusive rights over independently generated or unprotectable material is made. No official motorsport team, championship, game or venue endorsement is claimed. Names used historically for inspiration are referential; no rights in third-party marks are granted.
