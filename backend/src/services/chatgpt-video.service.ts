import { z } from 'zod';

const line = (max: number) => z.string().trim().min(1).max(max);
const latex = line(320).refine((value) => {
  if (/[\u0000-\u001f%$#~&]|\^\^|\\$/u.test(value)) return false;
  const commands = value.match(/\\(?:[a-zA-Z]+|.)/g) ?? [];
  return commands.every((command) =>
    /^\\(?:frac|dfrac|tfrac|sqrt|left|right|big|Big|cdot|times|div|pm|mp|le|leq|ge|geq|ne|neq|approx|infty|to|rightarrow|longrightarrow|Rightarrow|Longrightarrow|qquad|quad|ldots|cdots|mathrm|mathbf|text|alpha|beta|gamma|theta|pi|Delta|sum|lim|sin|cos|log|ln|vert|mid|lvert|rvert|[ ,;!|{}])$/.test(command),
  );
}, 'Usa LaTeX matemático simple, sin delimitadores ni macros personalizadas.');

const graph = z.object({
  coefficients: z.array(z.number().finite().min(-1000).max(1000)).min(1).max(5),
  absolute: z.boolean().optional(),
  xRange: z.tuple([z.number().finite(), z.number().finite()]),
  yRange: z.tuple([z.number().finite(), z.number().finite()]),
}).strict().refine(({ xRange, yRange }) =>
  [xRange, yRange].every(([min, max]) => min >= -1000 && max <= 1000 && max - min >= .1 && min <= 0 && max >= 0),
  'Cada intervalo de ejes debe incluir cero y tener amplitud de al menos 0,1.');

const image = z.string().regex(/^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}\.(?:png|jpe?g)$/i);

export const chatGptVideoSchema = z.object({
  version: z.literal(1),
  slug: z.string().regex(/^[a-z0-9][a-z0-9-]{0,62}$/),
  title: line(100),
  brand: z.enum(['matematica', 'ciencia']),
  scenes: z.array(z.object({
    heading: line(60),
    narration: line(560),
    latex: latex.optional(),
    image: image.optional(),
    graph: graph.optional(),
    holdSeconds: z.number().min(0).max(5).optional(),
  }).strict().refine(scene => !scene.graph || !scene.image, 'Usa gráfica o imagen por escena.')).min(3).max(24),
  cover: z.object({ title: line(60), latex: latex.optional(), image: image.optional(), graph: graph.optional() })
    .strict().refine(cover => !cover.graph || !cover.image, 'Usa gráfica o imagen en la portada.'),
  publication: z.object({
    tiktok: z.object({ caption: line(1500), hashtags: z.array(line(45)).max(8) }).strict(),
    youtube: z.object({
      title: line(100), description: line(3500), tags: z.array(line(50)).max(14),
    }).strict(),
  }).strict(),
}).strict();

export type ChatGptVideoDraft = z.infer<typeof chatGptVideoSchema>;

export const chatGptVideoBrief = {
  instructions: [
    'Redacta en español para estudiantes preuniversitarios. El primer fotograma debe mostrar el ejercicio completo y la locución debe preguntar qué se quiere resolver.',
    'Introduce una idea por escena, muestra un ejemplo antes de generalizar y deja una pausa antes de revelar la respuesta del reto.',
    'Usa LaTeX sencillo para la notación. Mantén el ejercicio original visible. Reserva la marca para la tarjeta final automática.',
    'Si puedes generar imágenes en ChatGPT, guárdalas junto al JSON y usa un nombre de archivo en image. La fórmula y la gráfica las compone el renderizador.',
    'Entrega el JSON validado. El comando de render es npm run video:chatgpt -- ruta/al/guion.json.',
  ],
  draftExample: {
    version: 1,
    slug: 'valor-absoluto',
    title: 'Cómo graficar el valor absoluto',
    brand: 'matematica',
    scenes: [
      { heading: '¿Cómo la graficarías?', narration: '¿Cómo graficarías esta función sin hacer una tabla larga?', latex: 'y=|x^2-4|' },
      { heading: 'Dibuja la función interior', narration: 'El tramo central está debajo del eje. Ahí la altura es negativa.', latex: 'g(x)=x^2-4', graph: { coefficients: [-4, 0, 1], xRange: [-3, 3], yRange: [-5, 6] } },
      { heading: 'Refleja el tramo negativo', narration: 'En equis igual a cero, la altura pasa de menos cuatro a cuatro.', latex: '|g(0)|=4', graph: { coefficients: [-4, 0, 1], absolute: true, xRange: [-3, 3], yRange: [-5, 6] } },
    ],
    cover: {
      title: 'Grafica el valor absoluto', latex: 'y=|x^2-4|',
      graph: { coefficients: [-4, 0, 1], absolute: true, xRange: [-3, 3], yRange: [-5, 6] },
    },
    publication: {
      tiktok: { caption: '¿Cómo graficas el valor absoluto? Prueba el método de reflexión.', hashtags: ['#ValorAbsoluto', '#Preuniversitario'] },
      youtube: { title: 'Cómo graficar el valor absoluto', description: 'Aprende a reflejar una parábola sobre el eje X.', tags: ['valor absoluto', 'funciones'] },
    },
  } satisfies ChatGptVideoDraft,
};
