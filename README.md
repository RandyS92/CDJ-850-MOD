# Pioneer CDJ-850 — Firmware Modificado (Edición Randy · Xone:92 & Audio Opt)

Firmware personalizado para **Pioneer CDJ-850 (MAIN v1.13)** basado en el proyecto open-source [`FruityLemonade/cdj-850-mods`](https://github.com/FruityLemonade/cdj-850-mods) (licencia GPL-2.0-or-later), extendido con un **filtro resonante estilo Allen & Heath Xone:92 (2x oversampled en DSP56371)**, control directo del **filtro digital del DAC PCM1742** y un **Soft-Limiter** optimizado para uso en vivo.

---

## Descarga directa (Versión cerrada v2)

El binario listo para instalar en pendrive FAT32 se encuentra en:

- [`releases/CDJ850_Xone92_v2_AudioOpt_Claudio/C850MAIN.UPD`](releases/CDJ850_Xone92_v2_AudioOpt_Claudio/C850MAIN.UPD) (`2,264,137` bytes)
- **SHA-256:** `580AAF2169793228B4D0CD7478BD50EDEF70354FB807EBFD672A75F259ADC2C9`

---

## Novedades agregadas en esta edición

### 1. Filtro Xone:92 SVF (DSP56371 · 2x Oversampled)
Implementado directamente en el DSP de audio Motorola/Freescale **DSP56371** (`P:$0080`) con respuesta resonante estilo **Allen & Heath Xone:92**:
- **Modos `HPF` (Pasa-Altos) y `LPF` (Pasa-Bajos):** seleccionables desde `UTILITY` -> `FILTER TYPE`.
- **Resonancia escalada en 8 niveles (`10%` a `100%`):** `10%`, `25%`, `40%`, `55%` *(por defecto)*, `70%`, `80%`, `90%`, `100%` desde `UTILITY` -> `FILTER RESO`.
- **Botón `MEMORY` como Kill-Switch instantáneo (`WAH KILL`: `ON` / `OFF`):**
  - **Toque corto en `MEMORY`:** enciende o apaga el filtro al instante (`WAH ON` / `WAH OFF`) manteniendo la frecuencia de corte guardada, con bypass inmediato y reseteo de estado interno en DSP (sin pendiente de caída ni ruidos residuales).
  - **Mantener `MEMORY` + girar el Jog:** barre la frecuencia de corte en vivo (~65 Hz a ~12.5 kHz en 32 pasos logarítmicos) y al soltar muestra `WAH SAVED`.
  - **Guardado diferido sin latencia en vivo:** la frecuencia elegida se aplica en RAM al instante (latencia cero) y se escribe en `PIONEER/MODSET.DAT` recién cuando el deck pasa a Pausa, Cue o Stop, evitando escrituras FAT en el pendrive mientras suena música.

### 2. Selector de Filtro Digital del DAC (`PCM1742`)
- Configurable en `UTILITY` -> `DAC FILTER`:
  - **`SHARP`** *(por defecto, `0x1405`)*: roll-off pronunciado, respuesta plana clínica hasta 20 kHz.
  - **`SLOW`** (`0x1425`): roll-off suave, reduce el *pre-ringing* en transientes (ataque más orgánico/suave en bombos y hi-hats).
- Escribe el Registro 20 del DAC **TI/Burr-Brown PCM1742** por SPI (`SSU0`) al cambiar la opción o al montar `MODSET.DAT`, sin agregar latencia al audio.

### 3. Soft-Limiter en DSP (`SOFT LIMITER`)
- Configurable en `UTILITY` -> `SOFT LIMITER`: **`OFF`** *(por defecto)* / **`ON`**.
- Compresor/limitador *soft-knee* 2:1 en el DSP56371 (`P:$0D50..$0D6B`) con umbral en **`-1.16 dBFS` (`0x700000`)**.
- Debajo de `-1.16 dBFS` es **100% bit-transparente** (conserva intacta la pegada de tracks comerciales); por encima redondea suavemente los picos extremos y los picos de resonancia alta (`80%–100%`) sin clipping digital duro.

---

## Funcionalidades heredadas del proyecto base (`cdj-850-mods` Experimental)

Todas las mejoras de la compilación **Experimental** del repositorio original están incluidas y activas:

### Audio y Formatos
- **Soporte FLAC (`flac`):** reproducción nativa de archivos `.flac` desde USB.
- **Audio Hi-Res (`hires`):** soporte para archivos **WAV y AIFF de 88.2 kHz y 96 kHz**.
- **Optimizaciones del pipeline PCM (`fast_prefill`, `pcm_zero_copy`, `wav_one_pass`, `wav_swap_half`):** pre-llenado reducido de 400 a 180 sectores para carga de tracks más rápida, copia directa al ring buffer y decodificación WAV en una sola pasada.

### Pantalla, Navegación y Beat Grid
- **Waveform con zoom en 50 Hz (`waveform`):** forma de onda móvil de alta fluidez en `INFO Page 1` con zoom regulable con el encoder rotativo (`close -> mid -> medium -> overview`).
- **Phase Meter e Info mejorada (`info_order`, `bpm_decimals`, `bpm999`):** BPM real con 2 decimales en `INFO`, rango de BPM extendido hasta `999.0`, tonalidad Camelot y rating visibles en pantalla.
- **Browser Mod (`browse`):** ordenamiento de tracks configurable y marcado de tracks ya reproducidos en USB.
- **Soporte exFAT (`exfat`):** lectura de pendrives formateados en **exFAT** además de FAT32.

### Performance, Loops, Tempo y Link
- **Hot Cues (`hot_cues`):** modo Hot Cue usando los botones `BEAT` (`BEAT SELECT + RELOOP` para armar/desarmar).
- **Beat Jump (`beat_jump`):** saltos cuantizados adelante/atrás (`BEAT SELECT + TRACK SEARCH` / `BEAT`).
- **Loop Roll / Slip Mode (`loop_roll`):** modo Slip con rollback automático al soltar el loop.
- **Loop Resize (`loop_resize`):** duplicar o dividir el loop activo al vuelo con `CALL </>` estilo CDJ-2000NXS2/3000 y guardar con `MEMORY`, más reseteo limpio al cargar track (`loop_load_reset`).
- **Quantize configurable (`quant_loops`):** cuantización de loops/cues con paso seleccionable en `UTILITY` (`1`, `1/2`, `1/4` beat).
- **Tempo WIDE en USB (`tempo_wide`):** habilita rango `WIDE` completo en modo USB.
- **Jog FX estilo CDJ-400 (`jog_fx`):** `BEAT SELECT + VINYL` activa `JOG FX` (`JET` / `BUBBLE`, `WAH`, `ROLL` / `TRANS` y `HOLD`).
- **USBdjLink (`usbb_link`):** enlace por USB-B para compartir librería, grids, historial y Tag List entre reproductores/puente.
- **Auto Standby (`auto_standby`) y Versión (`version_display`):** tiempo de apagado automático configurable en `UTILITY` (`20 / 40 / 60 / 120 MIN`) y versión visible en `VERSION No.`.

---

## Instalación en la CDJ-850

1. Formateá un pendrive USB en **FAT32** (MBR).
2. Copiá el archivo **`C850MAIN.UPD`** en la **raíz** del pendrive (sin carpetas).
3. Con la CDJ-850 **apagada** y sin pendrive conectado, mantené presionados **`USB SELECT` + `RELOOP/EXIT`** y encendé el equipo hasta que aparezca la pantalla de actualización.
4. Insertá el pendrive y esperá a que termine el flasheo y reinicie.

> **Importante:** Las configuraciones del mod (`WAH KILL`, `FILTER TYPE`, `FILTER RESO`, `DAC FILTER`, `SOFT LIMITER`, frecuencia guardada, etc.) se almacenan en `PIONEER/MODSET.DAT` dentro de tu pendrive de música.

---

## Créditos y Licencia

- Proyecto base y toolchain: [`FruityLemonade/cdj-850-mods`](https://github.com/FruityLemonade/cdj-850-mods)
- Licencia: **GNU General Public License v2.0 or later (`GPL-2.0-or-later`)** — ver [LICENSE](LICENSE).
