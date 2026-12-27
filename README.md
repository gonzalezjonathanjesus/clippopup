# ClipPopup

Dispositivo de Max for Live para Ableton Live que abre una ventanita flotante al lado del mouse para ajustar el clip seleccionado, sin ir a la vista de detalle.

## Qué controla

- **Gain** del clip: fader vertical, como el del Utility (con el valor en dB)
- **Pitch**: perilla y caja para los semitonos (−48 a +48), y caja para los cents (−50 a +49)
- **Warp** on/off y modo de warp (Beats, Tones, Texture, Re-Pitch, Complex, Complex Pro)

La ventana es compacta (Gain a la izquierda, Pitch a la derecha y Warp abajo, como la vista de clip de Live), translúcida, sin barra de título, y muestra el nombre del clip en una sola línea (los nombres largos se cortan con "…").

## Instalación

1. Descargá [`device/ClipPopup.amxd`](device/ClipPopup.amxd).
2. Arrastralo a cualquier pista de Live (el master va bien: siempre trabaja sobre el clip que tengas seleccionado, esté en la pista que esté).
3. Mapeá una tecla: apretá **Cmd+K** (Mac) o **Ctrl+K** (Windows), hacé clic en el botón **Mostrar** del dispositivo, apretá la tecla que quieras y salí del modo mapeo.

## Uso

- Hacé clic en un clip de audio y apretá tu tecla: la ventana aparece centrada sobre el mouse.
- Arrastrala desde la barra del nombre del clip para moverla.
- Volvé a apretar la tecla, apretá **Esc** o hacé clic en la **✕** amarilla para cerrarla.

## Estructura

```
device/ClipPopup.amxd    Dispositivo listo para arrastrar a Live
device/ClipPopup.maxpat  El mismo patch como .maxpat (si el .amxd no carga)
src/build.py             Script que genera los dos archivos
```

El patch se genera por código: para cambiar algo, editá `src/build.py` y corré

```
python3 src/build.py
```

Los archivos nuevos se escriben en `device/`.

### Si el .amxd no carga

Creá un **Max Audio Effect** vacío en Live y abrilo en el editor de Max. Después abrí `ClipPopup.maxpat` en Max, seleccioná todo, copiá, pegá en el dispositivo vacío y guardá.

## Requisitos

Ableton Live con Max for Live (Live Suite, o Standard con el add-on de Max for Live).
