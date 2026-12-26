# Límites conocidos

> Texto movido desde `CLAUDE.md` el 2026-12-13 (reorganización como índice), sin cambios de contenido salvo donde dice *[corregido 2026-12-13]*.

- Una serie espontánea **muy** regular es indistinguible de una estimulada por
  los tiempos solos. Ahí hay que mirar la amplitud y saber si el estimulador
  estaba encendido.
- `rhythm_split` necesita al menos 4 latidos estimulados y el 75 % de las
  ranuras ocupadas. Con `--frecuencia-estimulo` busca un tren por frecuencia
  configurada (solo a ±10 % de cada una: búsqueda dirigida); sin ella, un tren
  en todos los períodos. Ver `docs/separacion-estimuladas-espontaneas.md`.
- El grosor da un salto **positivo** en el fotograma de máxima velocidad: es
  motion blur, no engrosamiento. Usar siempre la medida robusta.
- **Fase 4: el chequeo `outlier_frac` < 10 % ya no es criterio de aceptación**
  (H24): el umbral de descarte se adapta al fotograma y, medido en 063 y 466,
  ordena las ROIs al revés del ruido del canal. La ROI se acepta por su forma
  (variación ≤ 6 %, contiene la cintura). `resumen` registra `outlier_frac` y el
  **error de modelo** (cuánto se aparta la parábola del borde de forma estable)
  como diagnóstico, sin umbral (en `RARITOS`: outliers 2.5–5.2 %, error de
  modelo 0.06–1.04 % del grosor; sin problemas).
- **Una vibración del montaje entra en `center_px` igual que una contracción** y
  el reporte no siempre la distingue. Video_583 tiene una en 71.9–73.9 s (~10 Hz,
  tiembla toda la imagen): da un 7.º candidato a 11 σ que la meseta deja afuera por
  poco. En Video_613 la vibración va hacia los dos lados y el control con la señal
  invertida la delata (NO REPORTABLE). Detectarla siempre necesita una referencia
  fija con textura: en 068, 304 y 341 los anillos del anclaje sirven.
- **Una burbuja ancha que aparece y desaparece puede contarse como contracción** (simulada, 2026-12-26,
  `data/_mediciones_fases/m14_burbuja/`): RANSAC no la descarta si ocupa un cuarto de la zona o más. No hay un caso real
  conocido; en las 60 contracciones informadas por bordes se mueve toda la zona. Un aviso ("una parte de la zona casi
  no se movio") marca la mayoría de las simuladas (92 de 103), no todas, y no ve una que tape toda la zona.
- **El método cuenta contracciones separadas por reposo.** Con actividad continua
  del tejido (068, 304) la oscilación cuenta como ruido y el conteo no aplica; hace
  falta otra medida (actividad), anotada en `docs/pendientes.md`.
- **Ventana de búsqueda del borde: ±15 px, o ±30 automática** si el borde se sale
  (068, 341). No usar ±30 para todos: en 466 engancha otro gradiente (5 → 2
  eventos). Un borde fuera de la ventana puede fallar **en silencio** (341: 0 %
  sin borde y 22 → 16 eventos); por eso se cuentan los bordes pegados al límite.
- Un evento a menos de media ventana del detrend del inicio o del fin queda
  marcado `junto_al_borde` (su línea base se estima con media ventana). El de
  Video_063 en 0.31 s es real (se ve en la señal cruda y por intensidad).
- Varias reglas salieron de pocos videos (piso de 40 columnas, "zona plana mejor
  que ancha", "meseta de k más bajo"). Lista en `docs/pendientes.md`, sección D.
- **Video_491 (36 Hz) es distinto de los otros cinco** y hay que consultarlo con el
  equipo antes de citarlo. Desde la Fase 2.2 da **2 eventos reportables** (13.0 y
  34.0 s): excursiones de ~1 s con el fondo plano, el doble de largas que las de
  los demás, y **en sentido contrario** (`signo` −1: la franja sube en la pantalla;
  en los otros cinco baja). Con la ventana fija de 2 s la mediana se comía esos
  eventos y el video salía "sin meseta". Una contracción sostenida ~1 s con
  estimulación a 36 Hz es compatible con un **tétanos fusionado** (meseta lisa,
  sin ondulación a la frecuencia del estímulo); el descarte anterior buscaba una
  ondulación a ~6 Hz, que un tétanos fusionado no tiene. No está confirmado.
- A 30 fps, TTP y RT50 no son medibles cuando la contracción dura menos de ~5
  fotogramas.
- **`--metodo textura` puede partir en dos una contracción muy rápida** (466: 6 eventos en vez de 5).
  En el fotograma de máxima velocidad la imagen sale movida y la correlación de fase pierde el
  enganche. Descartar esos fotogramas empeora (6 → 8/12/13), porque son el tramo rápido de la
  contracción. **Decisión de Franco (2026-12-14): se deja así.** 466 se mide con bordes (5, vigente) y
  los videos que necesitan textura no son el foco. Si hiciera falta: medir contra el fotograma de
  reposo en vez del anterior. Detalle: `data/_mediciones_fases/textura_falla_bordes/LEEME.md`.
- **En los 9 videos de Andrés el período del estimulador sale 10.10 s en vez de 10.00 (−1 % en la
  frecuencia)** *[agregado 2026-12-15]*. El programa confía en las marcas de tiempo del archivo. Lo más
  probable es que la cámara grabe a ~29.7 fps reales aunque el archivo diga 30, pero no está confirmado
  (haría falta el archivo original de la cámara). Ese ~1 % en frecuencias y tiempos no se corrige, y el
  aviso de marcas inventadas no lo detecta. Detalle: `docs/tecnun/documento-tecnico.md`, 3.5.
