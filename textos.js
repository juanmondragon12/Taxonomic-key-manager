/* Textos en los dos idiomas. El español es la clave de cada entrada y también lo que se muestra si falta la traducción.
   Lo usan el editor y la clave exportada; prueba_textos.js avisa si falta alguno. */
window.TEXTOS=(()=>{
const EN={
/* editor: cabecera e inicio */
'Preparador de claves':'Key Preparer','← Mis trabajos':'← My projects','Mis trabajos':'My projects','Reintentar':'Try again','Deshacer':'Undo','Exportar':'Export','Ver resultado':'View result','Ver clave':'View key','Abrir en el editor':'Open in the editor','Preparando la clave…':'Getting the key ready…','Título y cita leídos del PDF. Revísalos: pueden venir incompletos.':'Title and citation read from the PDF. Check them: they may be incomplete.','Una sobre otra':'Stacked','Lado a lado':'Side by side',
'Primero exporta':'Export first','Primero exporta. Trae todas las obras exportadas':'Export first. It includes every exported work','Descargar ZIP':'Download ZIP','Guardar copia':'Save a copy',
'Descarga un archivo con el PDF y lo que llevas, para seguir después o en otro equipo':'Downloads a file with the PDF and your progress, to continue later or on another computer',
'Suelta aquí el PDF de una clave, o haz clic para elegirlo':'Drop the PDF of a key here, or click to choose it','También sirve para abrir una copia guardada (.zip).':'You can also open a saved copy here (.zip).','Añadir un PDF o una copia':'Add a PDF or a saved copy',
'Todavía no hay ninguno.':'None yet.','Páginas del PDF':'PDF pages','Página':'Page','Página del PDF':'PDF page','Página {0}':'Page {0}','parece clave':'looks like a key','Idioma':'Language',
'Cerrar':'Close','Aceptar':'OK','Cancelar':'Cancel','Borrar':'Delete',
/* guardar */
'No hay conexión con el programa. ¿Sigue abierto?':'Cannot reach the program. Is it still open?','respuesta ilegible ({0})':'unreadable response ({0})','Guardando…':'Saving…','Guardado':'Saved','Cambios sin guardar':'Unsaved changes',
'Sin guardar: {0}':'Not saved: {0}','No se pudo guardar: {0}':'Could not save: {0}','Hay cambios sin guardar. Reintenta antes de salir.':'There are unsaved changes. Try again before leaving.',
'Hay paneles propuestos sin aceptar':'Some proposed panels have not been accepted','Página {0}. Si sales, se pierden.':'Page {0}. If you leave, they will be lost.','Salir sin aceptarlos':'Leave without accepting',
'Elige un PDF o una copia guardada (.zip).':'Choose a PDF or a saved copy (.zip).','Añadiendo el PDF…':'Adding the PDF…','No se pudo añadir: {0}':'Could not add it: {0}','No pude leer el texto de la página: {0}':'Could not read the text of the page: {0}',
'No se pudo descargar: {0}':'Could not download: {0}','¿Borrar «{0}»?':'Delete “{0}”?','Se borran el PDF y lo que llevas en este navegador. No se puede deshacer. Si quieres conservarlo, guarda antes una copia.':'The PDF and your progress will be deleted from this browser. This cannot be undone. To keep them, save a copy first.',
'Los trabajos se guardan en este navegador, que puede borrarlos (Safari lo hace tras varios días sin uso). Guarda una copia al terminar cada sesión.':'Projects are stored in this browser, which may delete them (Safari does so after several days without use). Save a copy at the end of each session.',
/* arranque web */
'Preparando el programa. La primera vez baja unos 45 MB; después abre más rápido, también sin internet.':'Getting the program ready. The first time it downloads about 45 MB; after that it opens faster, even offline.',
'El Preparador ya está abierto en otra pestaña. Cierra una de las dos y recarga esta página.':'Key Preparer is already open in another tab. Close one of them and reload this page.',
'No se pudo arrancar: {0}. Revisa la conexión, usa una versión reciente de Chrome, Edge, Firefox o Safari, y recarga la página.':'Could not start: {0}. Check your connection, use a recent version of Chrome, Edge, Firefox or Safari, and reload the page.',
/* ayuda */
'Cómo se usa':'How it works',
'Añade el PDF de un artículo con una clave. Tiene que traer texto que se pueda seleccionar; si es un escaneado, pásale OCR antes.':'Add the PDF of a paper with an identification key. Its text must be selectable; if it is a scan, run OCR on it first.',
'En «Clave», arrastra un rectángulo sobre cada columna de la clave y corrige lo que salga en «Pendientes».':'In “Key”, drag a rectangle over each column of the key and fix whatever appears under “To do”.',
'En «Figuras», pulsa «Proponer paneles» o dibújalos sobre la página. El recorte automático acierta unos tres de cada cuatro: revísalos.':'In “Figures”, press “Propose panels” or draw them on the page. Automatic cropping gets about three out of four right: check them.',
'Exporta y descarga el ZIP. Quien lo reciba lo descomprime y abre index.html, sin instalar nada.':'Export and download the ZIP. Whoever receives it unzips it and opens index.html, with nothing to install.',
'Al volver, «Ver clave», junto a cada trabajo, abre la clave sin pasar por el editor.':'When you come back, “View key”, next to each project, opens the key without going through the editor.',
'Tus PDF no salen de tu computador: todo ocurre dentro de este navegador.':'Your PDFs never leave your computer: everything happens inside this browser.',
'Las figuras y el texto de cada clave son de sus autores. Antes de publicar una clave exportada, revisa la licencia del artículo y cítalo.':'The figures and text of each key belong to their authors. Before publishing an exported key, check the licence of the paper and cite it.',
'Hecho por Juan Sebastián Mondragón Ocampo. Programa libre con licencia AGPL-3.0.':'Made by Juan Sebastián Mondragón Ocampo. Free software under the AGPL-3.0 licence.','Código y ayuda':'Source code and help',
/* pasos y barra */
'1. Datos':'1. Details','2. Clave':'2. Key','3. Figuras':'3. Figures','Seleccionar':'Select','Zona':'Area','Inicio':'Start','Añadir enlace':'Add link','Copiar texto':'Copy text','Crear paneles':'Create panels','Alejar':'Zoom out','Acercar':'Zoom in',
'Selecciona el texto con el ratón y cópialo con {0}C. Doble clic toma una palabra; triple clic, el párrafo.':'Select the text with the mouse and copy it with {0}C. Double-click takes a word; triple-click, the paragraph.',
'Arrastra sobre la página para crear un panel; arrastra uno para moverlo, o su esquina para cambiar el tamaño.':'Drag on the page to create a panel; drag a panel to move it, or its corner to resize it.',
'Haz clic en una alternativa para revisarla.':'Click a lead to check it.','Arrastra un rectángulo sobre cada columna de la clave, en orden de lectura.':'Drag a rectangle over each column of the key, in reading order.',
'Haz clic al comienzo del renglón donde empieza una alternativa.':'Click at the beginning of the line where a lead starts.','Con una alternativa seleccionada, arrastra sobre la cita que no se leyó.':'With a lead selected, drag over the figure citation that was missed.',
'Zona {0}':'Area {0}','Figura {0}':'Figure {0}','ninguna parte':'nowhere','otra clave':'another key',
/* datos */
'¿Qué número impreso tiene la página {0} del PDF, la que ves?':'What page number is printed on PDF page {0}, the one you see?','Este PDF es una imagen: no trae texto. Pásale OCR (reconocimiento de texto) antes de preparar la clave.':'This PDF is an image: it has no text. Run OCR (text recognition) on it before preparing the key.',
'Título de la obra':'Title of the work','Cita corta (autores y año)':'Short citation (authors and year)','Lo que escribas entre _guiones bajos_ sale en cursiva.':'Anything you type between _underscores_ is shown in italics.',
'Sirve para que las páginas se muestren con su número impreso. Si el número no coincide al pasar de página, vuelve a escribirlo.':'This lets pages be shown with their printed number. If the number does not match on another page, type it again.','Seguir con la clave':'Continue to the key',
/* clave */
'Título de la clave':'Title of the key','Cada clave necesita un título distinto.':'Each key needs a different title.','Especies':'Species','¿Borrar la clave «{0}»?':'Delete the key “{0}”?','Se pierden sus zonas, inicios y cambios. Puedes deshacerlo con {0}Z.':'Its areas, starts and changes will be lost. You can undo this with {0}Z.',
'Claves':'Keys','Añadir clave':'Add key','Renombrar':'Rename','No adivinar los inicios':'Do not guess where leads start','Márcalo si el texto del escaneado salió tan mal que aparecen pasos falsos: solo contarán los inicios que pongas tú.':'Tick this if the scanned text is so poor that false couplets appear: only the starts you place will count.',
'Todavía no hay zonas. Usa «Zona» y arrastra sobre cada columna de la clave.':'No areas yet. Use “Area” and drag over each column of the key.','Zonas ({0})':'Areas ({0})','{0}. Página {1}':'{0}. Page {1}','Borrar zona {0}':'Delete area {0}','Inicios puestos ({0})':'Starts placed ({0})',
'Página {0}: aquí no empieza ninguna':'Page {0}: no lead starts here','Página {0}: paso {1}':'Page {0}: couplet {1}','Borrar inicio {0}':'Delete start {0}','No encontré ningún paso en las zonas. Usa «Inicio» y haz clic donde empieza cada alternativa.':'No couplets were found in the areas. Use “Start” and click where each lead begins.',
'{0} pasos leídos.':'{0} couplets read.','{0}, paso {1}: ':'{0}, couplet {1}: ','Pendientes':'To do','Leyendo…':'Reading…','No hay pendientes.':'Nothing to do.','Paso {0}':'Couplet {0}','Volver a lo automático (borra tus cambios aquí)':'Back to automatic (deletes your changes here)','Esta alternativa ya no existe.':'This lead no longer exists.',
'Lleva a':'Leads to','Otro paso':'Another couplet','Un taxón':'A taxon','Otra clave':'Another key','Ninguna parte':'Nowhere','Número del paso':'Couplet number','Nombre del taxón':'Taxon name','Figuras del taxón (separadas por comas)':'Figures of the taxon (separated by commas)','Clave':'Key',
'Aviso sobre el destino (opcional)':'Note about the destination (optional)','Citas de figuras':'Figure citations','Enlace añadido: abre las figuras':'Added link: opens figures','Quitar este enlace':'Remove this link','«{0}» abre las figuras':'“{0}” opens figures','Aviso (para erratas, opcional)':'Note (for errata, optional)','No enlazar esta cita':'Do not link this citation',
'«{0}» sin enlace':'“{0}” not linked','Volver a enlazar':'Link again','Menciones sin enlazar revisadas':'Unlinked mentions checked','Primero añade una clave y dibuja su zona.':'First add a key and draw its area.','Haz clic dentro de una zona de la clave.':'Click inside an area of the key.','¿Qué número de paso empieza aquí?':'Which couplet number starts here?',
'Empieza este paso':'This couplet starts','Aquí no empieza ninguna':'No lead starts here','Escribe el número del paso.':'Type the couplet number.','Primero selecciona una alternativa (con «Seleccionar»).':'First select a lead (with “Select”).','Dibuja el enlace dentro de la alternativa seleccionada.':'Draw the link inside the selected lead.',
'¿Qué figuras abre este enlace?':'Which figures does this link open?','Separadas por comas, por ejemplo: 5A, 6':'Separated by commas, for example: 5A, 6','Escribe al menos una figura, por ejemplo 5A.':'Type at least one figure, for example 5A.',
/* figuras */
'No encontré dibujos en esta página.':'No drawings were found on this page.','Las figuras de esta página ya tienen paneles. Elige una lámina para volver a proponer los suyos.':'The figures on this page already have panels. Choose a plate to propose its panels again.','El pie anuncia {0} paneles y salieron {0}. Mira que las letras coincidan.':'The caption lists {0} panels and {0} were found. Check that the letters match.',
'El pie anuncia {0} paneles y salieron {1}: revísalos uno por uno.':'The caption lists {0} panels and {1} were found: check them one by one.','El pie no dice cuántos paneles hay: revísalos uno por uno.':'The caption does not say how many panels there are: check them one by one.','Láminas de la página {0}':'Plates on page {0}',
'Los paneles se crean directamente en la página: ':'Panels are created directly on the page: ','arrastra el ratón alrededor de cada dibujo, o pulsa «Proponer paneles» y corrige.':'drag the mouse around each drawing, or press “Propose panels” and correct them.','Figura {0} (detectada sola)':'Figure {0} (found automatically)','Ajustar a mano':'Adjust by hand','Lámina {0}':'Plate {0}',
'Otra lámina en esta página':'Another plate on this page','Aquí no se detectó ninguna sola (solo aparecen las que la clave cita). Dibuja los paneles o propónlos.':'None was found automatically here (only those cited by the key appear). Draw the panels or propose them.','Hay varias láminas en la página: escribe el número de esta.':'There are several plates on the page: type the number of this one.',
'Proponer paneles':'Propose panels','Figura {0}. ':'Figure {0}. ','Corrige la propuesta y acéptala.':'Correct the proposal and accept it.',' Reemplaza los paneles que ya tiene la lámina.':' It replaces the panels the plate already has.',' Después sigue la figura {0}.':' Figure {0} comes next.','Aceptar propuesta':'Accept','Otra propuesta':'Another proposal','Descartar':'Discard',
'Número de la figura (vacío: el del pie)':'Figure number (blank: the one in the caption)','Pie (vacío: el del PDF)':'Caption (blank: the one in the PDF)','Pie según el programa':'Caption as read by the program','Figura {0}: {1}':'Figure {0}: {1}','Los nombres entre _guiones bajos_ salen en cursiva.':'Names between _underscores_ are shown in italics.','Paneles':'Panels',
'Si las letras salieron en otro orden, arrastra las cajas: la de arriba toma la primera letra, la siguiente la segunda, y así.':'If the letters came out in a different order, drag the boxes: the top one takes the first letter, the next one the second, and so on.','Letra o número del panel':'Panel letter or number','Un panel se nombra con una letra o un número.':'A panel is named with a letter or a number.',
'El panel {0} pasó a ser {1}.':'Panel {0} is now {1}.','Arrastra para cambiar el orden':'Drag to change the order','Pie propio (opcional)':'Its own caption (optional)','Pie del panel {0}':'Caption of panel {0}','Subir el panel {0}':'Move panel {0} up','Bajar el panel {0}':'Move panel {0} down','Borrar el panel {0}':'Delete panel {0}','Borrar lámina':'Delete plate',
'Paneles citados sin recortar':'Cited panels not cropped yet','Mientras tanto, cada uno abre la lámina entera.':'Meanwhile, each one opens the whole plate.','{0} (página {1})':'{0} (page {1})','{0} (no sé en qué página está)':'{0} (page unknown)','No hay ninguno.':'None.',
/* exportar */
'No exporté: hay cambios sin guardar.':'Not exported: there are unsaved changes.','Exportando…':'Exporting…','Exportado en {0}.':'Exported to {0}.','Clave exportada. Mírala con «Ver resultado» o bájala con «Descargar ZIP». Guarda también una copia del trabajo.':'Key exported. See it with “View result” or get it with “Download ZIP”. Save a copy of the project too.',
'Quedan {0} errores por revisar en Pendientes.':'There are {0} errors left to check under To do.','Sin errores.':'No errors.','No se pudo exportar: {0}':'Could not export: {0}',
/* clave exportada */
'Claves en pantalla partida':'Keys in split view','Obra':'Work','Figuras del paso':'Figures of the couplet','p. {0}':'p. {0}','Primera alternativa':'First lead','Segunda alternativa':'Second lead','Tercera alternativa':'Third lead','Cuarta alternativa':'Fourth lead','Quinta alternativa':'Fifth lead','Sexta alternativa':'Sixth lead',
'Clave, {0}':'Key, {0}','Ver figura {0}':'View figure {0}','Ir al paso {0}':'Go to couplet {0}','Ir a la clave: {0}':'Go to the key: {0}','Ir a la clave del grupo {0}':'Go to the key of the {0} group','Ver {0}':'View {0}','Ir a un taxón':'Go to a taxon','Ir a una clave':'Go to a key','{0}, paso {1}':'{0}, couplet {1}','Grupo {0}':'{0} group','Grupos de especies':'Species groups',
'Anterior':'Previous','Siguiente':'Next','Lámina completa':'Whole plate','Ver figura':'View figure','Fijar':'Pin','Soltar':'Unpin','Hay dos figuras fijadas. Suelta una para ver otra.':'Two figures are pinned. Unpin one to view another.','La clave no cita figura para {0}.':'The key cites no figure for {0}.','sin figuras':'no figures',
'Volver al paso {0}':'Back to couplet {0}','Volver al {0}':'Back to {0}','Volver a grupos':'Back to groups','Volver a la clave anterior':'Back to the previous key','Volver':'Back','Lámina, {0}':'Plate, {0}','Este paso no cita figuras.':'This couplet cites no figures.',
};
/* mensajes que arma el motor en español, ya pasados por humano() en el editor */
const MOTOR=[
[/^Hay dos claves con el mismo título\.$/,'Two keys have the same title.'],
[/una zona no tiene texto/,'an area has no text'],[/ Si la página es una imagen escaneada, hay que pasarle OCR al PDF antes\./,' If the page is a scanned image, run OCR on the PDF first.'],
[/el enlace añadido quedó fuera de la zona o no tiene figuras/,'the added link is outside the area or has no figures'],
[/un inicio que marcaste en la página (\d+) no cae sobre ningún renglón/,'a start you placed on page $1 is not on any line'],
[/cambiaste el destino del paso (\S+), que ya no existe/,'you changed the destination of couplet $1, which no longer exists'],
[/¿cita cortada\?/,'citation cut short?'],[/^Lámina, página (\d+): sin pie; /,'Plate, page $1: no caption; '],[/^Lámina, página (\d+): sin imágenes; /,'Plate, page $1: no images; '],[/escribe el número y el pie$/,'type the number and the caption'],[/dibuja los paneles$/,'draw the panels'],
[/^figura (\S+): sin marca propia en el pie, lleva el pie entero/,'figure $1: not marked in the caption, so it carries the whole caption'],[/^figura (\S+) repetida \(páginas (\d+) y (\d+)\)/,'figure $1 is repeated (pages $2 and $3)'],
[/numeración (?=\[)/,'numbering '],[/una sola alternativa/,'only one lead'],[/(\d+) alternativas/,'$1 leads'],[/cita figura que no existe/,'cites a figure that does not exist'],[/mención sin enlazar/,'unlinked mention'],[/sin destino: /,'no destination: '],
[/clave inexistente /,'key does not exist: '],[/salto a paso inexistente /,'goes to a couplet that does not exist: '],[/figura del taxón que no existe/,'figure of the taxon does not exist'],[/al paso (\d+) no llega ninguna alternativa/,'no lead goes to couplet $1'],
[/el paso (\d+) dice venir del (\d+), pero llega desde/,'couplet $1 says it comes from $2, but it is reached from'],[/al paso (\d+) llegan (?=\[)/,'couplet $1 is reached from '],
[/^Ningún pie de figura tiene cursivas\. Si hay nombres científicos, escríbelos entre _guiones bajos_\.$/,'No figure caption has italics. If there are scientific names, type them between _underscores_.'],
[/^pies con posible nombre científico y sin cursiva: /,'captions that may have a scientific name without italics: '],
[/^el archivo no es un PDF legible o tiene contraseña$/,'the file is not a readable PDF or has a password'],[/^el ZIP no es una copia de un trabajo$/,'the ZIP is not a copy of a project'],[/^todavía no hay ninguna clave leída$/,'no key has been read yet'],[/^no existe$/,'it does not exist'],[/^error interno: /,'internal error: '],
[/^no queda espacio en el navegador$/,'the browser has run out of space'],[/^el navegador no dejó guardar$/,'the browser did not allow saving'],[/^origen no permitido$/,'origin not allowed'],
];
let idioma;try{idioma=localStorage.getItem('idioma')}catch{}
if(idioma!=='es'&&idioma!=='en')idioma=/^es\b/i.test(navigator.language||'')?'es':'en';
const T=(s,...v)=>(idioma==='en'&&EN[s]||s).replace(/\{(\d)\}/g,(_,i)=>v[i]);
const delMotor=t=>idioma==='en'?MOTOR.reduce((x,[a,b])=>x.replace(a,b),t):t;
/* «Español | English» */
function botones(alCambiar){
  const c=document.createElement('span');c.className='idioma';c.setAttribute('role','group');
  const pinta=()=>{document.documentElement.lang=idioma;c.setAttribute('aria-label',T('Idioma'));for(const b of c.children)b.setAttribute('aria-pressed',b.lang===idioma)};
  for(const[l,t]of[['es','Español'],['en','English']]){const b=document.createElement('button');b.type='button';b.lang=l;b.textContent=t;b.onclick=()=>{if(l===idioma)return;idioma=l;try{localStorage.setItem('idioma',l)}catch{}pinta();alCambiar()};c.append(b)}
  const e=document.createElement('style');e.textContent='.idioma{display:inline-flex;border:1px solid #b9c2bd;border-radius:6px;overflow:hidden}.idioma button{border:0;background:none;padding:4px 10px;font:inherit;font-size:14px;cursor:pointer}.idioma [aria-pressed=true]{background:#1a1d1b;color:#fff}';document.head.append(e);
  pinta();return c;
}
return{T,EN,MOTOR,delMotor,botones};
})();
