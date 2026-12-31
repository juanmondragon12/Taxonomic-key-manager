# Key Preparer

[Español](README.es.md)

Identifying a specimen takes time, and much of it goes into moving back and forth between the text of the key and its figures. Keeping several windows or screens open to follow a single key is uncomfortable.

I made Key Preparer to meet that need. It turns the PDF of a taxonomic key into a page where you work with the key and its figures at the same time: choose a couplet and its figures appear next to it. The key is easier to move through, and identification becomes more comfortable.

It is free and there is nothing to install: it runs in your browser.

**[Open Key Preparer](https://juanmondragon12.github.io/Taxonomic-key-manager/)**

See how it works in under two minutes (click the image):

[![Key Preparer video tutorial](video/tutorial-en.jpg)](https://juanmondragon12.github.io/Taxonomic-key-manager/video/tutorial-en.mp4)

![The editor with the panels of a plate](img/editor-en.png)

## Use it, suggest, and help me improve it

Try it with your own keys and tell me how it went. For any recommendation, request or problem, write to mondragonocampos@gmail.com or open an [issue on GitHub](https://github.com/juanmondragon12/Taxonomic-key-manager/issues). If something fails, tell me which paper you used and at which step it happened. If you write code, you can also propose changes to it.

## How it works

1. Drop the PDF of a paper with a key. The bar at the top shows the four stages and what is missing in each.
2. In **Key**, drag a rectangle over each column of the key. The program reads the couplets and lists what it could not work out under **To correct**.
3. In **Figures**, press **Propose panels**, or draw them on the page, and compare each letter with the printed one. Drag the images to change the order of the letters.
4. In **Check**, look at each couplet next to its figures and correct what needs it.
5. In **Export**, check the title and citation, which the program reads from the PDF, and press **Download the key**. Whoever receives it unzips it and opens `index.html` with a double click.
6. When you come back, **View key**, next to each project, opens it without going through the editor. You can bookmark that page.

![The exported key](img/clave-en.png)

The program and the exported keys have a button to switch between Spanish and English. The text of the key stays in the language of the paper.

## Your files

Your PDFs never leave your computer. Projects are stored in your browser, which may delete them: Safari does so after several days without use. Use **Save a copy** at the end of each session; the copy also opens on another computer.

## Limits

- The PDF needs selectable text. If it is a scan, run OCR on it first.
- Automatic cropping got 75% of the panels right in 34 works that were not used to tune it. Check every plate.
- It was made with keys to beetles (Scarabaeoidea). It should read other dichotomous keys, but they have not been tested.
- It needs a computer with a mouse and a recent browser. The first visit downloads about 45 MB; after that it also works offline.
- It has been tested on Windows with Edge, and on Mac. If you use it on Linux or with another browser, let me know how it went.

## Rights over the figures

The program is free, but the text and figures of each key belong to their authors and publishers. Before publishing an exported key, check the licence of the paper and cite it.

## Author and licence

Juan Sebastián Mondragón Ocampo, [ORCID 0009-0006-1179-9294](https://orcid.org/0009-0006-1179-9294). To cite it, use **Cite this repository** on GitHub.

[AGPL-3.0](LICENSE): you may use, copy and modify it. If you share a modified version, or offer it as a web page, you must share its code under the same licence. The keys you prepare are not covered by this licence. Libraries included: [THIRD_PARTY.md](THIRD_PARTY.md).

Screenshots and video: Rossini, Vaz-de-Mello & Zunino (2018), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Music in the video: "Spring In My Step"; it is not covered by the licence of the program.

## Running your own copy

This repository is the whole site. Download it and run `python -m http.server` in its folder, or publish it with GitHub Pages.
