# Preparador de claves

[English](README.md)

Convierte el PDF de una clave de identificación en una página donde cada paso muestra sus figuras al lado. No hay que instalar nada: funciona en el navegador, en Windows, Mac o Linux.

**[Abrir el Preparador de claves](https://juanmondragon12.github.io/preparador-de-claves/)**

![El editor con los paneles de una lámina](img/editor-es.png)

## Cómo se usa

1. Suelta el PDF de un artículo con una clave.
2. En **Clave**, arrastra un rectángulo sobre cada columna de la clave. El programa lee los pasos y deja en **Pendientes** lo que hay que revisar.
3. En **Figuras**, pulsa **Proponer paneles** o dibújalos sobre la página. Para cambiar el orden de las letras, arrastra las cajas.
4. Pulsa **Exportar** y luego **Descargar ZIP**. Quien lo reciba lo descomprime y abre `index.html` con doble clic.

![La clave exportada](img/clave-es.png)

El programa y las claves exportadas tienen un botón para cambiar entre español e inglés. El texto de la clave queda en el idioma del artículo.

## Tus archivos

Tus PDF no salen de tu computador. Los trabajos se guardan en el navegador, que puede borrarlos: Safari lo hace tras varios días sin uso. Usa **Guardar copia** al terminar cada sesión; la copia también se abre en otro equipo.

## Límites

- El PDF necesita texto que se pueda seleccionar. Si es un escaneado, pásale OCR (reconocimiento de texto) antes.
- El recorte automático acertó el 75 % de los paneles en 34 obras que no se usaron para ajustarlo. Revisa cada lámina.
- Se hizo con claves de escarabajos (Scarabaeoidea). Debería leer otras claves dicotómicas, pero no se han probado.
- Necesita un computador con ratón y un navegador reciente. La primera visita baja unos 45 MB; después funciona también sin internet.

## Derechos sobre las figuras

El programa es libre, pero el texto y las figuras de cada clave son de sus autores y editoriales. Antes de publicar una clave exportada, revisa la licencia del artículo y cítalo.

## Problemas y preguntas

Abre un [reporte](https://github.com/juanmondragon12/preparador-de-claves/issues) o escribe a mondragonocampos@gmail.com.

## Autor y licencia

Juan Sebastián Mondragón Ocampo, [ORCID 0009-0006-1179-9294](https://orcid.org/0009-0006-1179-9294). Para citarlo, usa **Cite this repository** en GitHub.

[AGPL-3.0](LICENSE): puedes usarlo, copiarlo y modificarlo. Si compartes una versión modificada, o la ofreces como página web, debes compartir su código con la misma licencia. Las claves que prepares no quedan bajo esta licencia. Bibliotecas incluidas: [THIRD_PARTY.md](THIRD_PARTY.md).

Capturas: Rossini, Vaz-de-Mello y Zunino (2018), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).

## Tener tu propia copia

Este repositorio es el sitio completo. Descárgalo y corre `python -m http.server` en su carpeta, o publícalo con GitHub Pages.
