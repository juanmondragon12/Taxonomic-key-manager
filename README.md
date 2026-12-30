# Key Preparer

[Español](README.es.md)

Turn the PDF of an identification key into a page where every couplet shows its figures next to it. Nothing to install: it runs in your browser, on Windows, Mac or Linux.

**[Open Key Preparer](https://juanmondragon12.github.io/preparador-de-claves/)**

![The editor with the panels of a plate](img/editor-en.png)

## How it works

1. Drop the PDF of a paper with a key.
2. In **Key**, drag a rectangle over each column of the key. The program reads the couplets and lists what needs checking under **To do**.
3. In **Figures**, press **Propose panels**, or draw them on the page. Drag the boxes to change the order of the letters.
4. Press **Export**, then **Download ZIP**. Whoever receives it unzips it and opens `index.html` with a double click.

![The exported key](img/clave-en.png)

The program and the exported keys have a button to switch between Spanish and English. The text of the key stays in the language of the paper.

## Your files

Your PDFs never leave your computer. Projects are stored in your browser, which may delete them: Safari does so after several days without use. Use **Save a copy** at the end of each session; the copy also opens on another computer.

## Limits

- The PDF needs selectable text. If it is a scan, run OCR on it first.
- Automatic cropping got 75% of the panels right in 34 works that were not used to tune it. Check every plate.
- It was made with keys to beetles (Scarabaeoidea). It should read other dichotomous keys, but they have not been tested.
- It needs a computer with a mouse and a recent browser. The first visit downloads about 45 MB; after that it also works offline.

## Rights over the figures

The program is free, but the text and figures of each key belong to their authors and publishers. Before publishing an exported key, check the licence of the paper and cite it.

## Problems and questions

Open an [issue](https://github.com/juanmondragon12/preparador-de-claves/issues) or write to mondragonocampos@gmail.com.

## Author and licence

Juan Sebastián Mondragón Ocampo, [ORCID 0009-0006-1179-9294](https://orcid.org/0009-0006-1179-9294). To cite it, use **Cite this repository** on GitHub.

[AGPL-3.0](LICENSE): you may use, copy and modify it. If you share a modified version, or offer it as a web page, you must share its code under the same licence. The keys you prepare are not covered by this licence. Libraries included: [THIRD_PARTY.md](THIRD_PARTY.md).

Screenshots: Rossini, Vaz-de-Mello & Zunino (2018), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).

## Running your own copy

This repository is the whole site. Download it and run `python -m http.server` in its folder, or publish it with GitHub Pages.
