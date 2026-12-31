# Preparador de claves

[English](README.md)

Identificar un ejemplar toma tiempo, y buena parte se va en ir y volver entre el texto de la clave y sus figuras. Tener varias ventanas o pantallas abiertas para seguir una sola clave es incómodo.

Hice el Preparador de claves para responder a esa necesidad. Convierte el PDF de una clave taxonómica en una página donde trabajas la clave y sus figuras al mismo tiempo: eliges un paso y sus figuras aparecen al lado. Así es más fácil recorrer la clave y la identificación se hace más cómoda.

Es gratis y no hay que instalar nada: funciona en el navegador.

**[Abrir el Preparador de claves](https://juanmondragon12.github.io/Taxonomic-key-manager/)**

Mira cómo funciona en menos de dos minutos (haz clic en la imagen):

[![Video tutorial del Preparador de claves](video/tutorial-es.jpg)](https://juanmondragon12.github.io/Taxonomic-key-manager/video/tutorial-es.mp4)

![El editor con los paneles de una lámina](img/editor-es.png)

## Úsalo, propón y ayúdame a mejorarlo

Pruébalo con tus propias claves y cuéntame cómo te fue. Para cualquier recomendación, solicitud o inconveniente, escribe a mondragonocampos@gmail.com o abre un [reporte en GitHub](https://github.com/juanmondragon12/Taxonomic-key-manager/issues). Si algo falla, dime qué artículo usaste y en qué paso ocurrió. Si programas, también puedes proponer cambios al código.

## Cómo se usa

1. Suelta el PDF de un artículo con una clave. Arriba verás cuatro etapas y lo que falta en cada una.
2. En **Clave**, arrastra un rectángulo sobre cada columna de la clave. El programa lee los pasos y pone en **Por corregir** lo que no entendió.
3. En **Figuras**, pulsa **Proponer los recortes** o dibújalos sobre la página, y compara cada letra con la impresa. Para cambiar el orden de las letras, arrastra las imágenes.
4. En **Revisar**, mira cada paso junto a sus figuras y corrige lo que haga falta.
5. En **Exportar**, revisa el título y la cita, que el programa lee del PDF, y pulsa **Descargar la clave**. Quien lo reciba lo descomprime y abre `index.html` con doble clic.
6. Al volver, **Ver clave**, junto a cada trabajo, la abre sin pasar por el editor. Esa página se puede guardar en los favoritos del navegador.

![La clave exportada](img/clave-es.png)

El programa y las claves exportadas tienen un botón para cambiar entre español e inglés. El texto de la clave queda en el idioma del artículo.

## Tus archivos

Tus PDF no salen de tu computador. Los trabajos se guardan en el navegador, que puede borrarlos: Safari lo hace tras varios días sin uso. Usa **Guardar copia** al terminar cada sesión; la copia también se abre en otro equipo.

## Límites

- El PDF necesita texto que se pueda seleccionar. Si es un escaneado, pásale OCR (reconocimiento de texto) antes.
- El recorte automático acertó el 75 % de los paneles en 34 obras que no se usaron para ajustarlo. Revisa cada lámina.
- Se hizo con claves de escarabajos (Scarabaeoidea). Debería leer otras claves dicotómicas, pero no se han probado.
- Necesita un computador con ratón y un navegador reciente. La primera visita baja unos 45 MB; después funciona también sin internet.
- Está probado en Windows con Edge y en Mac. Si lo usas en Linux o con otro navegador, cuéntame cómo te fue.

## Derechos sobre las figuras

El programa es libre, pero el texto y las figuras de cada clave son de sus autores y editoriales. Antes de publicar una clave exportada, revisa la licencia del artículo y cítalo.

## Autor y licencia

Juan Sebastián Mondragón Ocampo, [ORCID 0009-0006-1179-9294](https://orcid.org/0009-0006-1179-9294). Para citarlo, usa **Cite this repository** en GitHub.

[AGPL-3.0](LICENSE): puedes usarlo, copiarlo y modificarlo. Si compartes una versión modificada, o la ofreces como página web, debes compartir su código con la misma licencia. Las claves que prepares no quedan bajo esta licencia. Bibliotecas incluidas: [THIRD_PARTY.md](THIRD_PARTY.md).

Capturas y video: Rossini, Vaz-de-Mello y Zunino (2018), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Música del video: «Spring In My Step»; no queda bajo la licencia del programa.

## Tener tu propia copia

Este repositorio es el sitio completo. Descárgalo y corre `python -m http.server` en su carpeta, o publícalo con GitHub Pages.
