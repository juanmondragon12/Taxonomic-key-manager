# Key Preparer

**Turn the PDF of a taxonomic key into a page where every couplet shows its figures.**

[**Open the program**](https://juanmondragon12.github.io/Taxonomic-key-manager/) · [Try a finished key](https://juanmondragon12.github.io/Taxonomic-key-manager/demo/) · [Watch the video (under 2 minutes)](https://juanmondragon12.github.io/Taxonomic-key-manager/video/tutorial-en.mp4) · [Léelo en español](README.es.md)

[![The start page: choose a lead and the figures of the next couplet appear](img/key-en.gif)](https://juanmondragon12.github.io/Taxonomic-key-manager/demo/)

It is free, it runs in your browser and there is nothing to install. Your PDFs never leave your computer.

## Why I made it

Identifying a specimen takes time, and much of it goes into moving back and forth between the text of the key and its figures. Keeping several windows or screens open to follow a single key is uncomfortable.

I made Key Preparer to meet that need. You work with the key and its figures at the same time, so the key is easier to move through and identification becomes more comfortable.

## How it works

1. Drop the PDF of a paper with a key. The bar at the top shows the four stages and what is missing in each.
2. In **Key**, drag a rectangle over each column of the key. The program reads the couplets and lists what it could not work out under **To correct**.
3. In **Figures**, press **Propose panels**, or draw them on the page, and compare each letter with the printed one.
4. In **Check**, look at each couplet next to its figures and correct what needs it.
5. In **Export**, check the title and citation and press **Download the key**. Whoever receives it unzips it and opens `index.html` with a double click.

![Stage 2: the panels of a plate, each with its letter](img/editor-en.png)

The program and the exported keys switch between Spanish and English. The text of the key stays in the language of the paper.

## Before you start

- **Save a copy** at the end of each session. Projects are stored in your browser, which may delete them: Safari does so after several days without use. The copy also opens on another computer.
- The PDF needs selectable text. If it is a scan, run OCR (text recognition) on it first.
- Automatic cropping got 75% of the panels right in 34 works that were not used to tune it. Check every plate.
- It was made with keys to beetles (Scarabaeoidea). It should read other dichotomous keys, but they have not been tested.
- It needs a computer with a mouse and a recent browser. The first visit downloads about 45 MB; after that it also works offline.
- It has been tested on Windows with Edge, and on Mac.
- The text and figures of each key belong to their authors and publishers. Before publishing an exported key, check the licence of the paper and cite it.

## Help me improve it

Try it with your own keys and tell me how it went, above all with groups other than beetles, on Linux or with another browser. [Open an issue](https://github.com/juanmondragon12/Taxonomic-key-manager/issues/new/choose) or write to mondragonocampos@gmail.com. If something fails, tell me which paper you used and at which stage it happened. To propose changes to the code, see [CONTRIBUTING.md](CONTRIBUTING.md).

## What is in this repository

| Where | What |
|---|---|
| [`docs/`](docs) | The whole site, as GitHub Pages serves it |
| [`docs/index.html`](docs/index.html), [`docs/textos.js`](docs/textos.js) | The screen of the program and its texts in both languages |
| [`docs/app/`](docs/app) | The engine, in Python: reads the couplets, proposes the panels and exports the key |
| [`docs/motor.js`](docs/motor.js), [`docs/web.js`](docs/web.js), [`docs/sw.js`](docs/sw.js) | Run that engine inside the browser, also offline |
| [`docs/demo/`](docs/demo) | A finished key, as the program exports it |
| `docs/py/` | Libraries, unmodified: [THIRD_PARTY.md](THIRD_PARTY.md) |

To run your own copy, download the repository and run `python -m http.server` inside `docs/`, or publish it with GitHub Pages.

## Author, citation and licence

Juan Sebastián Mondragón Ocampo, [ORCID 0009-0006-1179-9294](https://orcid.org/0009-0006-1179-9294). To cite it, use **Cite this repository**, in the right column of this page. DOI: [doi.org/10.5281/zenodo.25835977](https://doi.org/10.5281/zenodo.25835977), which always leads to the latest version.

[AGPL-3.0](LICENSE): you may use, copy and modify it. If you share a modified version, or offer it as a web page, you must share its code under the same licence. The keys you prepare are not covered by this licence.

The finished key, the screenshots and the video use pages and cropped figures (some with the background removed) from Rossini, Vaz-de-Mello & Zunino (2018), [*European Journal of Taxonomy* 432](https://doi.org/10.5852/ejt.2018.432), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Music in the video: "Spring In My Step"; it is not covered by the licence of the program.
