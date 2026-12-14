# Fase 2 — Formato de presentación

Contexto de uso: viajeros overlander en un predio rural, celular, señal intermitente, sol directo, público ES/EN sin formación biológica.

| Formato | A favor | En contra |
|---|---|---|
| A. PDF/infografía imprimible | Funciona sin señal, se puede plastificar en el predio | Difícil de leer en celular, no se filtra ni busca, pesado de actualizar |
| B. Proyecto en iNaturalist | Fotos reales, comunidad valida, gratis | Requiere cuenta y señal; no cuenta la historia del predio |
| **C. Página HTML única, offline, tipo "guía de campo" con fichas** | Un solo archivo; abre sin internet una vez descargado; búsqueda y filtros; ES/EN; se comparte por enlace o QR; se imprime | Sin fotos reales (se usan íconos/SVG) hasta tener fotos propias |

**Recomendación: C** [Probable: es el formato que mejor resiste mala conectividad y permite filtrar por lo que el huésped tiene delante].

Arquitectura de información:
1. Portada: qué es el lugar (sin coordenadas exactas), cómo usar la guía, conmutador ES/EN.
2. Cifras: n.º de plantas confirmadas, n.º de animales esperables, nativas vs. introducidas.
3. Filtros: Flora / Fauna · Nativa / Introducida · Confirmada en predio / Esperable · ⚠ tóxica · búsqueda por nombre.
4. Fichas: nombre común, nombre científico aceptado (y el escrito si es sinónimo), familia, origen, dato curioso, fauna asociada, advertencia, etiqueta de evidencia, fuente con enlace.
5. "Quién come de quién": interacciones planta → fauna.
6. Seguridad: plantas tóxicas a no consumir y cuidado con mascotas.
7. Método y vacíos: cómo se levantó la información y qué falta registrar.
8. Impresión: hoja de estilos para imprimir.

Decisión de privacidad: la versión pública NO muestra las coordenadas exactas del predio; solo "entre El Peñol y Guatapé, ~2.000 m".
