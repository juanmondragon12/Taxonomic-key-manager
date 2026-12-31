# Preparador de claves

**Convierte el PDF de una clave taxonómica en una página donde cada paso muestra sus figuras.**

[**Abrir el programa**](https://juanmondragon12.github.io/Taxonomic-key-manager/) · [Probar una clave terminada](https://juanmondragon12.github.io/Taxonomic-key-manager/demo/) · [Ver el video (menos de 2 minutos)](https://juanmondragon12.github.io/Taxonomic-key-manager/video/tutorial-es.mp4) · [Read it in English](README.md)

[![La portada del programa: eliges una alternativa y aparecen las figuras del paso siguiente](img/key-es.gif)](https://juanmondragon12.github.io/Taxonomic-key-manager/demo/)

Es gratis, funciona en el navegador y no hay que instalar nada. Tus PDF no salen de tu computador.

## Por qué lo hice

Identificar un ejemplar toma tiempo, y buena parte se va en ir y volver entre el texto de la clave y sus figuras. Tener varias ventanas o pantallas abiertas para seguir una sola clave es incómodo.

Hice el Preparador de claves para responder a esa necesidad. Trabajas la clave y sus figuras al mismo tiempo, así que es más fácil recorrerla y la identificación se hace más cómoda.

## Cómo se usa

1. Suelta el PDF de un artículo con una clave. Arriba verás cuatro etapas y lo que falta en cada una.
2. En **Clave**, arrastra un rectángulo sobre cada columna de la clave. El programa lee los pasos y pone en **Por corregir** lo que no entendió.
3. En **Figuras**, pulsa **Proponer los recortes** o dibújalos sobre la página, y compara cada letra con la impresa.
4. En **Revisar**, mira cada paso junto a sus figuras y corrige lo que haga falta.
5. En **Exportar**, revisa el título y la cita y pulsa **Descargar la clave**. Quien la reciba la descomprime y abre `index.html` con doble clic.

![Etapa 2: los recortes de una lámina, cada uno con su letra](img/editor-es.png)

El programa y las claves exportadas cambian entre español e inglés. El texto de la clave queda en el idioma del artículo.

## Antes de empezar

- Usa **Guardar copia** al terminar cada sesión. Los trabajos se guardan en el navegador, que puede borrarlos: Safari lo hace tras varios días sin uso. La copia también se abre en otro equipo.
- El PDF necesita texto que se pueda seleccionar. Si es un escaneado, pásale OCR (reconocimiento de texto) antes.
- El recorte automático acertó el 75 % de los recortes en 34 obras que no se usaron para ajustarlo. Revisa cada lámina.
- Se hizo con claves de escarabajos (Scarabaeoidea). Debería leer otras claves dicotómicas, pero no se han probado.
- Necesita un computador con ratón y un navegador reciente. La primera visita baja unos 45 MB; después funciona también sin internet.
- Está probado en Windows con Edge y en Mac.
- El texto y las figuras de cada clave son de sus autores y editoriales. Antes de publicar una clave exportada, revisa la licencia del artículo y cítalo.

## Ayúdame a mejorarlo

Pruébalo con tus propias claves y cuéntame cómo te fue, sobre todo con otros grupos, en Linux o con otro navegador. [Abre un reporte](https://github.com/juanmondragon12/Taxonomic-key-manager/issues/new/choose) o escribe a mondragonocampos@gmail.com. Si algo falla, dime qué artículo usaste y en qué etapa ocurrió. Para proponer cambios al código, mira [CONTRIBUTING.md](CONTRIBUTING.md).

## Qué hay en este repositorio

| Dónde | Qué es |
|---|---|
| [`docs/`](docs) | El sitio completo, como lo sirve GitHub Pages |
| [`docs/index.html`](docs/index.html), [`docs/textos.js`](docs/textos.js) | La pantalla del programa y sus textos en los dos idiomas |
| [`docs/app/`](docs/app) | El motor, en Python: lee los pasos, propone los recortes y exporta la clave |
| [`docs/motor.js`](docs/motor.js), [`docs/web.js`](docs/web.js), [`docs/sw.js`](docs/sw.js) | Corren ese motor dentro del navegador, también sin internet |
| [`docs/demo/`](docs/demo) | Una clave terminada, como la exporta el programa |
| `docs/py/` | Bibliotecas, sin modificar: [THIRD_PARTY.md](THIRD_PARTY.md) |

Para tener tu propia copia, descarga el repositorio y corre `python -m http.server` dentro de `docs/`, o publícalo con GitHub Pages.

## Autor, cita y licencia

Juan Sebastián Mondragón Ocampo, [ORCID 0009-0006-1179-9294](https://orcid.org/0009-0006-1179-9294). Para citarlo, usa **Cite this repository**, en la columna derecha de esta página. DOI: [doi.org/10.5281/zenodo.25835977](https://doi.org/10.5281/zenodo.25835977), que siempre lleva a la versión más reciente.

[AGPL-3.0](LICENSE): puedes usarlo, copiarlo y modificarlo. Si compartes una versión modificada, o la ofreces como página web, debes compartir su código con la misma licencia. Las claves que prepares no quedan bajo esta licencia.

La clave terminada, las capturas y el video usan páginas y figuras recortadas (algunas sin fondo) de Rossini, Vaz-de-Mello y Zunino (2018), [*European Journal of Taxonomy* 432](https://doi.org/10.5852/ejt.2018.432), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Música del video: «Spring In My Step»; no queda bajo la licencia del programa.
